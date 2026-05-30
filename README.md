# postinstall-package-scanner

`postinstall-package-scanner` is a Python tool that scans npm package metadata and prints only packages that define a `scripts.postinstall` lifecycle script.

It is intended as a lightweight inspection aid for checking projects before installing or reviewing dependencies. It never executes package scripts; it only reads `package.json` files that already exist on disk.

## Features

- Scans a project directory, a `node_modules` directory, or a single package directory.
- Detects regular packages under `node_modules/*/package.json`.
- Detects scoped packages under `node_modules/@scope/*/package.json`.
- Prints only packages with `scripts.postinstall`.
- Skips invalid or unreadable `package.json` files with a warning.
- Uses only the Python standard library.

## Usage

```powershell
python .\list_postinstall_packages.py C:\path\to\project
```

If `python` is not on `PATH`, call the Python executable directly:

```powershell
C:\path\to\python.exe .\list_postinstall_packages.py C:\path\to\project
```

## Output

Each matching package is printed as one line:

```text
name@version<TAB>absolute\path\to\package.json
```

Example:

```text
@scope/scoped-with-postinstall@2.0.0	C:\repo\node_modules\@scope\scoped-with-postinstall\package.json
normal-with-postinstall@1.0.0	C:\repo\node_modules\normal-with-postinstall\package.json
```

If no package defines `scripts.postinstall`, stdout is empty.

Warnings, such as invalid JSON, are written to stderr.

## Exit Codes

| Code | Meaning |
| --- | --- |
| `0` | Scan completed successfully. |
| `2` | The target directory does not exist or is not a directory. |

## Development

Run the tests with:

```powershell
python -m unittest discover -s tests
```

The project has no third-party runtime dependencies.

## License

MIT
