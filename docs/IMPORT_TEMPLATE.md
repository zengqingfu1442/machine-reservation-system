# Machine Bulk Import Template

This document describes the Excel format for bulk importing machines.

## Excel File Format

The Excel file should have the following columns in the first row (header):

| Column | Required | Description | Example |
|--------|----------|-------------|---------|
| IP | Yes | Machine IP address | 192.168.1.100 |
| Hostname | No | Machine hostname | web-server-01 |
| Subnet | No | Network subnet in CIDR notation | 192.168.1.0/24 |
| Department | Yes | Department name | IT, R&D, Finance, etc. |
| OS Type | Yes | Operating system type | linux or windows |
| SSH Port | No | SSH port number (default: 22) | 22, 2222, etc. |
| Description | No | Machine description | Production web server |

## Example Data

```
IP              | Hostname      | Subnet          | Department | OS Type | SSH Port | Description
192.168.1.100   | web-server-01 | 192.168.1.0/24  | IT         | linux   | 22       | Production web server
192.168.1.101   | web-server-02 | 192.168.1.0/24  | IT         | linux   | 22       | Backup web server
10.0.0.50       | db-server     | 10.0.0.0/24     | R&D        | linux   | 22       | PostgreSQL database
172.16.0.10     | win-server    | 172.16.0.0/24   | Finance    | windows | 22       | Windows file server
```

## Notes

- The first row must be the header row
- Empty rows will be skipped
- If a machine with the same IP already exists, it will be skipped
- OS Type must be either "linux" or "windows" (case-insensitive)
- SSH Port defaults to 22 if not specified
- All text fields are trimmed of whitespace

## Import Process

1. Go to Admin Panel → Manage Machines
2. Click "Import" button
3. Select your Excel file (.xlsx or .xls)
4. Click "Import"
5. Review the import results showing success/failure counts

## Error Handling

If any rows fail to import, you'll see error messages indicating:
- Which row number failed
- The reason for failure (e.g., duplicate IP, invalid format)

You can fix the errors and re-import the file.
