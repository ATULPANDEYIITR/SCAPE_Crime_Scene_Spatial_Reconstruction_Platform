# Local deployment and operations

SCAPE is deployed as a local application with a CLI and optional Tkinter desktop workspace. It is intentionally not configured as a public website or hosted service because scene records and coordinates may be sensitive. Install it on an organization-managed workstation or approved isolated host, then keep the data directory on an authorized storage volume.

## Supported runtime

- Python 3.11 or newer.
- Windows PowerShell 5.1 or PowerShell 7 on Windows.
- Linux or macOS with a Python virtual environment.
- No third-party runtime packages, database server, API key or network service.
- Optional desktop UI requires a Python distribution with Tkinter/Tcl-Tk support.

Development and CI tools (pytest and Ruff) are not required for normal operation.

## Windows workstation installation

From a PowerShell window in the repository checkout:

~~~powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install.ps1
~~~

The installer checks for Python 3.11+, creates a project-local virtual environment, installs the package and creates the default local data folder under:

~~~text
%LOCALAPPDATA%\SCAPE\data\scenes
~~~

Run SCAPE through the wrapper:

~~~powershell
.\scripts\run-scape.ps1 --help
.\scripts\run-scape.ps1 --data-dir "$env:LOCALAPPDATA\SCAPE\data\scenes" list-scenes
~~~

The CLI and desktop wrappers set SCAPE_DATA_DIR for their process when it has not already been supplied. They do not change machine-wide environment variables or install a Windows service.

## Manual installation (Windows, Linux or macOS)

~~~powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install .
~~~

On Linux or macOS:

~~~bash
python3 -m venv .venv
.venv/bin/python -m pip install .
~~~

Run the installed `scape` command from the activated environment. Run `scape-desktop` to open the optional local workspace. Set SCAPE_DATA_DIR to the approved scene directory before running commands. On PowerShell:

~~~powershell
$env:SCAPE_DATA_DIR = "$env:LOCALAPPDATA\SCAPE\data\scenes"
scape list-scenes
~~~

On Linux or macOS:

~~~bash
export SCAPE_DATA_DIR="$HOME/.local/share/scape/scenes"
scape list-scenes
~~~

## Verify the installation

Check Tkinter support without opening a window using `scape-desktop --check`. Exercise the hidden-window desktop workflows with synthetic data using `scape-desktop --self-test`. Run the complete CLI recovery smoke test on Windows:

~~~powershell
.\scripts\smoke-test.ps1
~~~

This creates a temporary synthetic scene, records one synthetic point, verifies it, backs it up, restores it to a separate temporary directory and verifies the restored event chain. The script deletes only its own temporary test directories.

For development validation on Windows, install the development tools into the project virtual environment and run the verifier:

~~~powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\scripts\verify.ps1
~~~

On Linux or macOS:

~~~bash
python -m pip install -e .
python -m pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
python -m compileall -q src main.py tests
~~~

The GitHub Actions workflow runs these checks on Python 3.11-3.15, builds and installs the wheel in isolation, exercises backup/restore on Linux, and runs the Windows PowerShell install, hidden-window desktop functional self-test and CLI recovery smoke test on a Windows runner.

## Data directory and access control

- Use a dedicated folder on an organization-approved encrypted and access-controlled volume.
- Restrict read/write access to authorized operators under the applicable agency procedure.
- Do not store operational records in the Git checkout, consumer sync folders, public cloud buckets or unapproved removable media.
- Keep scene files, CSV files, SVGs, JSON summaries and backups outside the repository.
- Back up to a separately controlled approved storage location. Test restoration from a copy before relying on the backup.
- Establish retention, deletion, transfer and incident-response procedures outside SCAPE.

SCAPE does not encrypt stored files itself, manage Windows ACLs, authenticate operators or provide role-based access control. The operating system and agency-approved storage controls must supply those protections.

## Offline operation and updates

After installation, normal commands run locally and do not contact a remote service. Updates are delivered through a reviewed source checkout or approved package artifact. Validate the new version against synthetic data before pointing it at an operational data directory. Preserve a verified backup before an application update.

## Why there is no public deployment

The repository provides no approved hosted evidence environment, identity provider, key management, retention controls or operational security review. Exposing scene records through a public API or generic serverless platform would be inappropriate. A public product demo must use synthetic data only and should be separately designed and reviewed.

## Rollback

1. Stop all SCAPE processes using the data directory.
2. Preserve the current application and data directories.
3. Install the previously reviewed application version in a separate environment.
4. Restore a verified native scene backup only into an empty target data directory.
5. Run `scape verify --scene-id SCENE_ID` for each restored scene.
6. Compare the restored scene and event-chain head hashes with the source backup record before returning to use.

Do not overwrite a damaged or potentially evidentiary source file during recovery. Preserve it and follow the approved incident procedure.
