import paramiko
import io
import json
from typing import Literal
from app.core.config import settings
from app.models import SudoLevel


class SSHService:
    """Service for executing remote SSH commands on target machines."""

    def __init__(self):
        self.master_user = settings.MASTER_SSH_USER
        self.master_key_path = settings.MASTER_SSH_KEY_PATH
        self.master_password = settings.MASTER_SSH_PASSWORD

    def _get_ssh_client(self, host: str, port: int = 22) -> paramiko.SSHClient:
        """Create and return an SSH client connected to the target host."""
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        # Try key-based auth first, then password
        try:
            if self.master_key_path:
                private_key = paramiko.RSAKey.from_private_key_file(self.master_key_path)
                client.connect(
                    hostname=host,
                    port=port,
                    username=self.master_user,
                    pkey=private_key,
                    timeout=30,
                )
            elif self.master_password:
                client.connect(
                    hostname=host,
                    port=port,
                    username=self.master_user,
                    password=self.master_password,
                    timeout=30,
                )
            else:
                raise ValueError("No SSH credentials configured")
        except Exception as e:
            raise ConnectionError(f"Failed to connect to {host}:{port}: {str(e)}")

        return client

    def _execute_command(self, client: paramiko.SSHClient, command: str) -> tuple[str, str, int]:
        """Execute a command and return stdout, stderr, and exit code."""
        stdin, stdout, stderr = client.exec_command(command, timeout=60)
        exit_code = stdout.channel.recv_exit_status()
        return stdout.read().decode(), stderr.read().decode(), exit_code

    def create_user(
        self,
        host: str,
        port: int,
        username: str,
        os_type: Literal["linux", "windows"],
    ) -> tuple[bool, str]:
        """Create a local OS user on the target machine."""
        client = None
        try:
            client = self._get_ssh_client(host, port)

            if os_type == "linux":
                # Check if user exists
                _, _, exit_code = self._execute_command(client, f"id {username}")
                if exit_code == 0:
                    return True, f"User {username} already exists"

                # Create user with home directory
                cmd = f"useradd -m -s /bin/bash {username}"
                stdout, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0:
                    return False, f"Failed to create user: {stderr}"

                # Create .ssh directory
                ssh_dir = f"/home/{username}/.ssh"
                cmds = [
                    f"mkdir -p {ssh_dir}",
                    f"chmod 700 {ssh_dir}",
                    f"touch {ssh_dir}/authorized_keys",
                    f"chmod 600 {ssh_dir}/authorized_keys",
                    f"chown -R {username}:{username} {ssh_dir}",
                ]
                for cmd in cmds:
                    _, stderr, exit_code = self._execute_command(client, cmd)
                    if exit_code != 0:
                        return False, f"Failed to setup SSH directory: {stderr}"

            else:  # Windows
                # Windows OpenSSH user creation
                cmd = f"net user {username} /add"
                stdout, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0 and "already exists" not in stderr.lower():
                    return False, f"Failed to create Windows user: {stderr}"

            return True, f"User {username} created successfully"

        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()

    def add_public_key(
        self,
        host: str,
        port: int,
        username: str,
        public_key: str,
        os_type: Literal["linux", "windows"],
    ) -> tuple[bool, str]:
        """Add a public key to the user's authorized_keys file."""
        client = None
        try:
            client = self._get_ssh_client(host, port)

            if os_type == "linux":
                auth_keys_file = f"/home/{username}/.ssh/authorized_keys"
                # Escape single quotes in the key
                escaped_key = public_key.replace("'", "'\\''")
                # Check if key already exists
                check_cmd = f"grep -F '{escaped_key}' {auth_keys_file}"
                _, _, exit_code = self._execute_command(client, check_cmd)
                if exit_code == 0:
                    return True, "Public key already exists"

                # Append key
                cmd = f"echo '{escaped_key}' >> {auth_keys_file}"
                _, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0:
                    return False, f"Failed to add public key: {stderr}"

            else:  # Windows
                # Windows OpenSSH stores keys in different location
                auth_keys_file = f"C:\\Users\\{username}\\.ssh\\authorized_keys"
                cmd = f'echo {public_key} >> "{auth_keys_file}"'
                _, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0:
                    return False, f"Failed to add public key: {stderr}"

            return True, "Public key added successfully"

        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()

    def remove_public_key(
        self,
        host: str,
        port: int,
        username: str,
        public_key: str,
        os_type: Literal["linux", "windows"],
    ) -> tuple[bool, str]:
        """Remove a public key from the user's authorized_keys file."""
        client = None
        try:
            client = self._get_ssh_client(host, port)

            if os_type == "linux":
                auth_keys_file = f"/home/{username}/.ssh/authorized_keys"
                # Use grep -v to remove the line containing the key
                escaped_key = public_key.replace("/", "\\/").replace("'", "'\\''")
                cmd = f"grep -v -F '{escaped_key}' {auth_keys_file} > {auth_keys_file}.tmp && mv {auth_keys_file}.tmp {auth_keys_file}"
                _, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0:
                    return False, f"Failed to remove public key: {stderr}"

            else:  # Windows
                # For Windows, we need a different approach
                return False, "Windows key removal not implemented"

            return True, "Public key removed successfully"

        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()

    def configure_sudo(
        self,
        host: str,
        port: int,
        username: str,
        sudo_level: SudoLevel,
        restricted_commands: str | None = None,
    ) -> tuple[bool, str]:
        """Configure sudo permissions for a user."""
        client = None
        try:
            client = self._get_ssh_client(host, port)

            sudoers_file = f"/etc/sudoers.d/{username}"

            if sudo_level == SudoLevel.NONE:
                # Remove sudoers file
                cmd = f"rm -f {sudoers_file}"
                _, stderr, exit_code = self._execute_command(client, cmd)
                if exit_code != 0:
                    return False, f"Failed to remove sudo permissions: {stderr}"
                return True, "Sudo permissions removed"

            elif sudo_level == SudoLevel.FULL:
                # Full sudo access (but prevent modifying sshd_config)
                sudoers_content = f"""# Sudo configuration for {username}
{username} ALL=(ALL:ALL) ALL
{username} ALL=(ALL:ALL) !/usr/bin/vim /etc/ssh/sshd_config
{username} ALL=(ALL:ALL) !/usr/bin/nano /etc/ssh/sshd_config
{username} ALL=(ALL:ALL) !/bin/cat * > /etc/ssh/sshd_config
{username} ALL=(ALL:ALL) !/usr/bin/tee /etc/ssh/sshd_config
"""

            elif sudo_level == SudoLevel.RESTRICTED:
                # Restricted sudo - only specific commands
                if restricted_commands:
                    try:
                        commands = json.loads(restricted_commands)
                        cmd_list = ", ".join(commands)
                    except json.JSONDecodeError:
                        cmd_list = (
                            "/usr/bin/apt update, /usr/bin/apt install *, /usr/bin/apt remove *"
                        )
                else:
                    cmd_list = "/usr/bin/apt update, /usr/bin/apt install *, /usr/bin/apt remove *"

                sudoers_content = f"""# Restricted sudo configuration for {username}
{username} ALL=(ALL:ALL) NOPASSWD: {cmd_list}
"""

            # Write sudoers file
            escaped_content = sudoers_content.replace("'", "'\\''")
            cmd = f"echo '{escaped_content}' > {sudoers_file} && chmod 440 {sudoers_file}"
            _, stderr, exit_code = self._execute_command(client, cmd)
            if exit_code != 0:
                return False, f"Failed to configure sudo: {stderr}"

            # Validate sudoers file
            cmd = f"visudo -c -f {sudoers_file}"
            _, stderr, exit_code = self._execute_command(client, cmd)
            if exit_code != 0:
                # Remove invalid file
                self._execute_command(client, f"rm -f {sudoers_file}")
                return False, f"Invalid sudoers configuration: {stderr}"

            return True, f"Sudo level set to {sudo_level.value}"

        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()

    def remove_user_access(
        self,
        host: str,
        port: int,
        username: str,
        os_type: Literal["linux", "windows"],
    ) -> tuple[bool, str]:
        """Remove user's SSH access and kill active sessions."""
        client = None
        try:
            client = self._get_ssh_client(host, port)

            if os_type == "linux":
                # Remove authorized_keys
                auth_keys_file = f"/home/{username}/.ssh/authorized_keys"
                self._execute_command(client, f"rm -f {auth_keys_file}")

                # Remove sudoers file
                self._execute_command(client, f"rm -f /etc/sudoers.d/{username}")

                # Kill all user sessions
                self._execute_command(client, f"pkill -u {username} || true")

            else:  # Windows
                # Windows cleanup
                self._execute_command(
                    client, f'del /f "C:\\Users\\{username}\\.ssh\\authorized_keys"'
                )

            return True, f"Access removed for user {username}"

        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()

    def test_connection(self, host: str, port: int = 22) -> tuple[bool, str]:
        """Test SSH connection to a host."""
        client = None
        try:
            client = self._get_ssh_client(host, port)
            stdout, _, exit_code = self._execute_command(client, "hostname")
            if exit_code == 0:
                return True, f"Connected successfully to {stdout.strip()}"
            return False, "Connection failed"
        except Exception as e:
            return False, str(e)
        finally:
            if client:
                client.close()


# Singleton instance
ssh_service = SSHService()
