# Instructor Setup Guide

## Bob Links

- **Download Bob:** [https://bob.ibm.com/download](https://bob.ibm.com/download)
- **Bob Status Page:** [https://status.bob.ibm.com/](https://status.bob.ibm.com/)

## How to Get a Bob Team for the Workshop

To run this workshop, you must provision Bob licenses for your attendees. There are two paths, both described in the [Bob license provisioning guide](https://ibm.box.com/s/eiwj5zdqayajgo4xmpt4w5jjv9da3n5o). Choose a path before you reserve anything.

### Path 1 — Faster provisioning, no admin page

- Provisioning is faster than Path 2.
- You don't get the admin page, so you can't view the team or add users to the plan.
- You can still give attendees access with the TechZone **Share** feature.

### Path 2 — About one week, includes the admin page

- Provisioning takes about one week, so plan ahead.
- You get the admin page, where you can view the team and add users to the plan.

## How to Get an IBM i Virtual Machine (aka LPAR)

To complete this lab, you need access to an IBM i environment. You can provision a free IBM i LPAR through **IBM TechZone**.

1. Go to [https://techzone.ibm.com](https://techzone.ibm.com) and log in with your IBM ID.
2. Search for **"IBM i"** in the catalog, and select an **IBM i 7.6** environment (e.g. **"IBM i 7.6 IBM Cloud PowerVS VSI"**). Go to this Collection: https://techzone.ibm.com/collection/techzone-certified-power-vs-base-vms and book your IBM i 7.6 Virtual Machine.

3. Click **Reserve** and fill in the reservation form:
   - **Purpose:** Demo / Self-Education / Test / Pilot
   - **Opportunity information:** misc. information related to your activity.
   - **Geography:** pick the region closest to the client
   - **Form defaults:** Keep the default values for the other configuration fields:
     - CPU: 0.25
     - Memory: 4 GB
     - Boot volume: 100 GB
     - Second volume: None
     - Network interface: Public
4. Submit the reservation. Within a few minutes you'll receive an email with your LPAR's **hostname/IP Address**, **port**, **user profile**, **private key** and **password**.
5. Ensure that this reservation is extended to at least the end of the Bob team/account reservation (see [How to Get a Bob Team for the Workshop](#how-to-get-a-bob-team-for-the-workshop)).

## Prepare Your Private Key

SSH refuses to use a private key (`primary_key.pem`) that is readable by other users on your machine. You must set appropriate file permissions depending on your operating system.

### macOS / Linux
Open your local **Terminal**, navigate to the directory holding your private key, and restrict its permissions:
```bash
chmod 600 primary_key.pem
```

### Windows
Open local **PowerShell** and navigate to the directory holding your private key.

1. First, check who has access to the key file:
```powershell
icacls primary_key.pem
```
2. Your account must retain access, but other users or groups must not have read access. Run the following command (as Administrator if it fails) to remove inherited permissions and grant read-only access exclusively to your user profile:
```powershell
icacls primary_key.pem /inheritance:r /grant:r "$($env:USERNAME):R"
```
3. Run the verification again:
```powershell
icacls primary_key.pem
```
4. ⚠️ **Only if** `icacls` still lists an unusual `BUILTIN\BUILTIN` entry (SID `S-1-5-32`) after running the command above, remove that specific entry:
```powershell
icacls primary_key.pem /remove:g "*S-1-5-32"
```

## Deliver the Private Key to Attendees (Optional Encryption)

**Encrypting the key is optional. It is not required.** It is an extra step for customers who want the key protected while it travels. If you do not need it, deliver `primary_key.pem` another way, for example through Box (see the delivery table below).

Attendee step 0.4 tells attendees to double-click a zip file and enter a password. If you encrypt the key, use a method that opens that way, with no extra software.

### Option A — Password-protected zip (optional, recommended when a customer wants the key protected)

The zip is created on a Mac, in **Terminal**. Windows creation steps are not covered here.

1. Go to the folder that holds the key and create the zip:
```bash
cd ~/Downloads && zip -e primary_key_protected.zip primary_key.pem
```
2. When prompted, enter a password, then enter it again to verify.
3. Send `primary_key_protected.zip` to the attendees. Send the password on a **different channel** from the zip (for example, an encrypted email). Never put the password in the same message as the zip.
4. Attendees double-click the zip, enter the password and get `primary_key.pem` (attendee step 0.4).

Tested by a colleague on a Mac and on a Windows machine: the attendee just double-clicks the zip and enters the password.

### No file encryption

Rely on the delivery channel instead: use Box with named access and an expiry (see the table below).

### Which delivery method?

| Method | When to use | Password sent how | Caveat |
|---|---|---|---|
| Box | Default choice. Customers are normally fine with Box. | No zip password. Access is controlled by Box named access and an expiry. | The Box link must be limited to the attendees and expire after the workshop. |
| Encrypted zip by email (Option A) | The customer wants the key protected in transit. | Separately from the zip, for example by encrypted email. | Accepted by one customer so far. Do not assume every customer accepts it. |
| Customer-approved channel | The customer has its own file-transfer policy. | Depends on the customer. | Depends on the customer. |
| Customer-held key | The customer generates or holds the key. | Depends on the customer. | Depends on the customer. |

For wording to use with attendees, see the **Secure Credential Sharing** template in [Email Templates](#email-templates) ([Box link](https://ibm.box.com/s/se63fx2rxwd9y9kpfslbw8v4v3hl4o4n)).

## IBM i LPAR Setup for FLGHT400 (pick EITHER Option 1 OR Option 2)

### Option 1 — Restore & Clone the FLIGHT400 Application via script (programmatic and faster way)

> **Fast path for multi-user labs.** This replaces the manual "Run `Install-Flight400.sql`, then ask Bob to `CPYLIB` N times" flow (Option 2, steps 6–8). A single script restores the master library **and** creates one isolated copy per attendee (`FLGHT401`, `FLGHT402`, …). Recommended for **20+ participants**.
>
> ℹ️ **You no longer edit `Install-Flight400.sql`.** The IFS path is passed to the script with the `-f` flag instead of hand-editing `v_ifs_path`. The SQL script is kept only as a manual fallback.

#### 1 — Create a new local workspace
- On your laptop, create an empty folder — for example `~/ibmi-lab`.
- In Bob IDE go to **File → Open Folder** and open this new folder.
- Download [`setup_flight400_lab.sh`](https://github.com/agz-16/updated-flight400-lab/blob/main/instructor-setup/setup_flight400_lab.sh) from GitHub into that folder. Use the **download button** on the file page (not your browser's "Save page as"). On Windows, if the file is saved as `setup_flight400_lab.sh.txt`, remove the `.txt`.

#### 2 — Download the save file into your workspace
- From the [Box Folder](https://ibm.box.com/v/flight400-box), download **FLGHT400.FILE** and move it into the same `~/ibmi-lab` folder as the script.
- This is an IBM i save file — a binary archive that contains the entire FLIGHT400 application (programs, source members, and database files), ready to be restored onto your LPAR.

#### 3 — Connect Bob IDE to your IBM i
- In the Bob IDE Activity Bar, click the **IBM i** icon (plug icon).
- Click **➕ New Connection** and enter the details from your TechZone reservation:
  - **IP/Host:** `<your-lpar-public-ip-address>`
  - **Username:** `<your-user-profile>`
  - **Password / Private Key:** as provided by TechZone (leave Password empty and set the key path if using PowerVS).
- Click **Connect**. 

#### 4 — Deploy the files to the IFS
- In the Bob IDE **Explorer**, right-click **`setup_flight400_lab.sh`** and choose **Deploy Selected Files**. You might have to first set the deployment target on the iseries to something like `/home/ITZUSER/builds/ibmi-lab`. Note the target IFS path shown in the output panel (e.g. `/home/ITZUSER/builds/ibmi-lab`).
- `ITZUSER` is the TechZone default user profile. If your username differs, the real path is shown by **Copy Path** in step 5.
- Right-click **`FLGHT400.FILE`** and choose **Deploy Selected Files** to upload it to the same IFS directory.
  ☕ This may take a minute or two — perfect time for a coffee break!

#### 5 — Get the IFS path of the save file
- In the IBM i sidebar, expand **IFS Browser** and navigate to the upload directory from step 4 above.
- Right-click **FLGHT400.FILE** and choose **Copy Path**. It will look like:
  `/home/ITZUSER/builds/ibmi-lab/FLGHT400.FILE`
- Keep this path handy — you'll pass it to the script with `-f` in the next step.

#### 6 — Open a PASE / SSH shell on the IBM i
The script runs **on the IBM i** in a PASE bash shell (it uses the native `system` command). Open a terminal one of these ways:
- In Bob IDE, open a **Terminal → New Terminal**
- Prepare your private key by setting correct permissions (see [Prepare Your Private Key](#prepare-your-private-key)) and ensure it is in your `ibmi-lab` folder.
- SSH into the LPAR directly: `ssh -i primary_key.pem <myuser>@<myIPaddress>`
- Change into the deploy directory, e.g. `cd /home/ITZUSER/builds/ibmi-lab`.

#### 7 — Preview the setup (dry run — changes nothing)
Always preview first. Replace the path and headcount with your own values (`-n` = number of participants):

```bash
bash setup_flight400_lab.sh \
  -f /home/ITZUSER/builds/ibmi-lab/FLGHT400.FILE \
  -n 20 \
  --dry-run
```

Confirm from the output that:
- The **IFS path** is correct.
- The clone names come out as **FLGHT401 … FLGHT420** (zero-padded, not FLGHT41).
- The **participant count** matches your class size.

#### 8 — Run the setup for real
When the preview looks right, run the **same command with `--dry-run` removed**:

```bash
bash setup_flight400_lab.sh \
  -f /home/ITZUSER/builds/ibmi-lab/FLGHT400.FILE \
  -n 20
```

The script will, in order:
1. Restore the master library **FLGHT400** from the save file (`CRTSAVF` → `CPYFRMSTMF` → `RSTLIB` → `CHGOWN`).
   (The script copies the uploaded `FLGHT400.FILE` into a save file object `QGPL/FLIGHT400`. That is an internal name, not the uploaded file.)
2. Clone it into **FLGHT401 … FLGHT4nn**, one isolated copy per attendee (`CPYLIB`).
3. Print an **attendee assignment table** (Student / Library / Dev Port / React App URL) to share with the class.

✅ The FLIGHT400 application is now restored and cloned for every participant.
✅ **Keep `FLGHT400` as the untouched golden master — do not assign it to a participant.** Attendees start at `FLGHT401`. If someone corrupts their library, you can re-run a clone from the master.
✅ Make sure each attendee has **only their own** `FLGHT4nn` on their library list (not `FLGHT400`).

![Copies complete](../pics/copies-complete.png)

##### Handy variations
| Goal | Command |
|---|---|
| Master already restored — clone only | `bash setup_flight400_lab.sh --skip-restore -n 30` |
| Restore the master only, no clones | `bash setup_flight400_lab.sh -f <IFS_PATH> --restore-only` |
| Explicit library range (e.g. 401–424) | `bash setup_flight400_lab.sh -f <IFS_PATH> --range 1 24` |
| Overwrite existing libraries | add `--force` |
| See each CL command as it runs | add `-v` |
| Save file has a different SAVLIB name inside | add `--savlib <NAME>` |

### Option 2 — Restore the FLIGHT400 Application via the SQL file (legacy way)

In this section you will deploy the FLIGHT400 save file to your IBM i LPAR and restore the application library. Please skip if Flight400 is already installed and go to the first Exercise.

#### 1 — Create a new local workspace

1. On your laptop, create an empty folder — for example `~/ibmi-lab`.
2. In Bob IDE go to **File → Open Folder** and open this new folder.
   Bob IDE will use this folder as your local workspace.
3. Download [`Install-Flight400.sql`](https://github.com/agz-16/updated-flight400-lab/blob/main/instructor-setup/Install-Flight400.sql) from GitHub into that folder. Use the **download button** on the file page (not "Save page as"). On Windows, if the file is saved with a `.txt` extension, remove it.

#### 2 — Download the save file into your workspace

From the [Box Folder](https://ibm.box.com/v/flight400-box), download **`FLGHT400.FILE`** and move it into the same `~/ibmi-lab` folder as `Install-Flight400.sql`.
This is an IBM i save file — a binary archive that contains the entire FLIGHT400 application (programs, source members, and database files), ready to be restored directly onto your LPAR.

Both files should now be visible in the IBM Bob IDE **Explorer** panel:

| File | Description |
|---|---|
| `FLGHT400.FILE` | IBM i save file containing the FLIGHT400 application |
| `Install-Flight400.sql` | SQL script that restores the application on IBM i |

#### 3 — Connect Bob IDE to your IBM i

1. In the Bob IDE Activity Bar, click the **IBM i** icon (plug icon).
2. Click **➕ New Connection** and enter the details from your TechZone reservation:
   - **IP/Host:** `<your-lpar-public-ip-address>`
   - **Username:** `<your-user-profile>`
   - **Password:** `<your-password>`
   - **Private Key:** If using PowerVS, leave the **Password** field empty, download the private key, and set its path in this field.
3. Click **Connect**. A green status bar message confirms a successful connection.

#### 4 — Deploy the files to the IFS

1. In the Bob IDE **Explorer**, right-click on **`Install-Flight400.sql`**.
2. Choose **Deploy Selected Files**.  
   This uploads the entire workspace to an IFS directory on IBM i. The target IFS path is shown in the output panel — note it (e.g. `/home/ITZUSER/builds/ibmi-lab`). Note: you may get an error in the bottom right of the Bob panel where you have to set the deploy location. Keep the default or change it, then click deploy. 
3. In the Bob IDE **Explorer**, right-click on **`FLGHT400.FILE`**.
4. Choose **Deploy Selected Files**. 
   This uploads the entire workspace to an IFS directory on IBM i. The target IFS path is shown in the output panel — note it (e.g. `/home/ITZUSER/builds/ibmi-lab`).

> ☕ This may take a minute or two, Perfect time for a coffee break! 

The Save File `FLGHT400.FILE` contains the code, programs, database files etc. Everything you need to run the application. 

#### 5 — Verify the upload in the IFS Browser

1. In the IBM i sidebar, expand **IFS Browser**.
2. Navigate to the upload directory noted above (e.g. `/home/ITZUSER/builds/ibmi-lab`).
3. You should see `FLGHT400.FILE` and `Install-Flight400.sql` listed.
4. Right-click on `FLGHT400.FILE` and choose **Copy Path**. It will look something like:  
   `/home/ITZUSER/builds/ibmi-lab/FLGHT400.FILE`

#### 6 — Update the SQL install script

1. Open `Install-Flight400.sql` in the Bob IDE editor.
2. Locate and update these variables at the top of the script:
   - **`v_ifs_path`** — set to the IFS path you just copied (e.g. `/home/ITZUSER/builds/ibmi-lab/FLGHT400.FILE`)
   - **`v_rst_lib`** — target library name after restore (default: `FLGHT400`; change only if needed)
   - **`v_owner`** — *(optional)* owner profile for the restored library. Leave as `NULL` to use `CURRENT_USER` automatically, or set explicitly (e.g. `DEFAULT 'MYPROFILE'`) to override.

3. Save the file (`Ctrl+S` / `Cmd+S`).

#### 7 — Run the SQL script

1. In the **IFS Browser**, refresh the folder. You should see `Install-Flight400.sql` updated. **Note: If it is not automatically updated, manually edit them in the IFS as you did in step 6 and save the file.**
2. Right-click `Install-Flight400.sql` → **Run Action** → **Run SQL Statements**.
3. Wait for the script to execute (create save file, restore library, update library ownership).  
   The output console will confirm each step. The final `RSTLIB` command restores the full **FLIGHT400** library including programs, source members, and database files.

#### 8 — Copy the Library if you need a multi-user setup
1. Run CPYLIB FROMLIB(FLGHT400) TOLIB(FLGHT401) (and so on) so each participant gets their own isolated copy.
2. You can ask Bob to run the command: 
   > Run CPYLIB FROMLIB(FLGHT400) TOLIB(FLGHT401) (and so on) so each participant gets their own isolated copy. I have X participants.
3. Bob will create libraries FLGHT401 through FLGHT4nn, each containing a full copy of all objects from FLGHT400. Each participant should then have their assigned library (e.g. FLGHT401) added to their library list.

> **Instructor:** Share this table with students before the lab starts. Each student uses their assigned library and dev port throughout all exercises. This applies to both Option 1 and Option 2 (the Option 1 script prints the same table).

| Student # | Library | Dev Port | React App URL |
|:---------:|---------|:--------:|---------------|
| 1  | FLGHT401 | 3001 | http://localhost:3001 |
| 2  | FLGHT402 | 3002 | http://localhost:3002 |
| 3  | FLGHT403 | 3003 | http://localhost:3003 |
| 4  | FLGHT404 | 3004 | http://localhost:3004 |
| … | … | … | … |
| 20 | FLGHT420 | 3020 | http://localhost:3020 |

> 💡 The **Dev Port** is only needed if you complete **Exercise 4 (Optional)**. When Bob asks you to pin your Vite dev server to a port, use the value from the **Dev Port** column above. Your React app will then be reachable at the **React App URL** shown — provided your SSH tunnel from Exercise 4, step 4.4 is active.

> ✅ **End of Quick Setup.** The FLIGHT400 application is now restored on your IBM i in the `FLGHT4nn` library.

> ✅ Make sure `FLGHT4nn` library is in your library list (in the Code for i settings).

> ✅ If you have a 5250 terminal to your IBM i available, you can add the library to your lib list with `ADDLIBLE FLGHT4nn` if not already done, and launch the application from the CL (Green Screen) command prompt: `GO FLGHT4nn/FRSMAIN`.

> 💡 **Want to explore or troubleshoot the green-screen app?** See the [FLIGHT400 Quick Reference Guide](../FLIGHT400-GUIDE.md) for navigation tips, menu structure, and common operations.

### Set a Password for Green-Screen Sign-on

By default, users authenticate to Bob using their private keys. However, signing in to the 5250 green screen terminal requires a password. To set a password for the student user profile (e.g. `ITZUSER`):

1. Open an SSH terminal to the IBM i (as described in Option 1, step 6).
2. Run the following command in PASE:
```bash
system "CHGUSRPRF USRPRF(ITZUSER) PASSWORD('NEWPASSWORD')"
```

**Notes:**
- Replace `NEWPASSWORD` with the actual lab password you wish to use. The actual password should be shared with attendees out of band, just like private keys and IPs. Do not commit actual passwords to version control.
- The password is only used for 5250 green screen sign-on; attendees connecting via Bob use the private key.

## Enable the 5250 Terminal (Install tn5250 Once)

Certified PowerVS Base VMs from TechZone ship without the `tn5250` package. Until it is installed, opening a 5250 terminal from Bob fails with:

> 5250 terminal is not supported. Please install tn5250 via yum on the remote system.

Install it once on the IBM i, before the session. Attendees then do not need to do anything. The 5250 terminal is optional in the lab (attendees can finish the exercises without it), but it is used to show the original green-screen application.

#### 1 — Ask Bob to install it

1. In Bob, switch to **IBM i Developer** mode.
2. Send this prompt:

```
I'm getting the error "5250 terminal is not supported. Please install tn5250 via yum on the remote system." in the Code for IBM i VS Code extension. Please install tn5250 on my remote IBM i system, make sure it's in the default PATH, and set up my user profile so it's available in login shells. After that, tell me to reconnect using "Connect and Reload Server Settings" in VS Code.
```

In the reference run, Bob ran `yum install` for `tn5250-0.17.6-1`, then updated `/home/ITZUSER/.profile` and `/QOpenSys/etc/profile.local` so `/QOpenSys/pkgs/bin` is on the PATH for login shells.

#### 2 — Reconnect and open the 5250 terminal

1. Disconnect from the IBM i.
2. In the IBM i sidebar, right-click the server and choose **Connect and Reload Server Settings**.
3. Hover over the gear in the status bar, click **Terminals**, and choose **5250**.

Expected result: the IBM i **Sign On** screen appears.

Signing in to 5250 needs the password you set in [Set a Password for Green-Screen Sign-on](#set-a-password-for-green-screen-sign-on). Share it with attendees out of band.

#### Reference

Bob L3 Lab setup page: [step viii: Connect to the IBM i LPAR](https://pages.github.ibm.com/cdbienko/bob-ibmi-rpg/setup/#vii-connect-to-the-ibm-i-lpar).

## Install Node.js 22 (Required for Exercise 4 only)

Exercise 4 (Optional: Generate a React Carbon App from a Green Screen) runs a Vite/React app on the IBM i, which needs Node.js 22. Install it once on the IBM i partition used for the workshop, before the session starts. Skip this if you are not running Exercise 4.

Run these commands in an SSH / PASE terminal on the IBM i (see Option 1, step 6), or ask Bob to run them. The `/QOpenSys/pkgs/...` paths are IBM i PASE paths.

#### 1 — Install Node.js 22

```bash
/QOpenSys/pkgs/bin/yum install -y nodejs22
```

#### 2 — Verify the installation

```bash
/QOpenSys/pkgs/lib/nodejs22/bin/node --version
/QOpenSys/pkgs/lib/nodejs22/bin/node \
  /QOpenSys/pkgs/lib/nodejs22/lib/node_modules/npm/bin/npm-cli.js --version
```

Expected results:
- Node.js: `v22.x.x`
- npm: `10.x.x`

## Troubleshooting

Known problems, from the instructor's point of view: what to check and what to tell the attendee. The Vite, tunnel and blank-page rows are all **Exercise 4 (optional)** issues.

| Symptom | Likely cause | Fix (what to check / tell the attendee) |
|---|---|---|
| First connection to the IBM i times out or drops | Many attendees sign in at the same moment and the server queues incoming connections. | Tell the attendee to wait 15–30 seconds and click connect again. Warn the whole class about this before everyone connects at once. |
| SSH says `UNPROTECTED PRIVATE KEY FILE` | Other users on the attendee's laptop can read `primary_key.pem`. | Have the attendee fix the key permissions. Commands for macOS / Linux and Windows are in [Prepare Your Private Key](#prepare-your-private-key). Mostly affects Windows. |
| Exercise 4: Bob looks stuck starting Vite | The Vite task in Bob is stuck, but the server may already be running. | Do not recreate the project. Stop only the stuck Bob task. In an IBM i PASE terminal in Bob, check that Vite is running (`ps -ef \| grep '[v]ite'`) and that the attendee's port answers (`curl -I http://127.0.0.1:30nn`, where `30nn` is the attendee's Dev Port). `HTTP 200` means the server responds, but not that the React page renders. Continue with the SSH tunnel step. |
| Exercise 4: the SSH tunnel will not start, or the browser says "connection refused" | The tunnel command was run in the wrong terminal, the key file was not found, the first-connection host fingerprint prompt was not answered, or the tunnel window was closed. | Check in order: the command runs in PowerShell / Terminal **on the attendee's laptop**, not in Bob's PASE terminal; the key file exists in the current folder; the host fingerprint prompt on the first connection was confirmed with you before typing `yes`; the tunnel terminal window is still open (if it is back at a plain prompt, the tunnel stopped, so run it again). If the local port is already used on the laptop, keep the remote port and forward to a different local port (for example `8080`). |
| Exercise 4: the browser page is blank | Usually a JavaScript error from an import Bob generated that does not exist in the installed Carbon version (in `src/CreateOrder.jsx`). | Have the attendee open the browser console (F12) and hard refresh, then fix the specific red error. Do not regenerate the project. Known cases: `Airplane` from `@carbon/icons-react` should be `Plane`; `Divider` from `@carbon/react` does not exist and should be `<hr className="cds--divider" />`. Bob can fix it if asked to check the named imports against `node_modules`, without starting another server. IBM Plex font `404` messages in the console are harmless. |

## Pre-Session Checklist

Run through this before the session. Each row links to the section that explains how to do it.

| Done | Item | How to check | Section |
|:---:|---|---|---|
| ☐ | Bob access provisioned and attendees assigned the **Premium Package for i** | Every attendee has access to Bob with the Premium Package for i. | [How to Get a Bob Team](#how-to-get-a-bob-team-for-the-workshop) |
| ☐ | LPAR reservation extended past the Bob team dates | Compare the end dates of the two TechZone reservations. | [How to Get an LPAR](#how-to-get-an-ibm-i-virtual-machine-aka-lpar) |
| ☐ | Private key delivered and works | `ssh -i primary_key.pem <myuser>@<myIPaddress>` connects without `UNPROTECTED PRIVATE KEY FILE`. | [Prepare Your Private Key](#prepare-your-private-key), [Deliver the Private Key](#deliver-the-private-key-to-attendees-optional-encryption) |
| ☐ | `FLGHT400` and `FLGHT401…FLGHT4nn` exist | In a PASE terminal, run `system "CHKOBJ OBJ(QSYS/FLGHT4nn) OBJTYPE(*LIB)"` for `FLGHT400` and for each attendee library (replace `FLGHT4nn` with the library name). No error message means the library exists. This is the same check the script uses. | [IBM i LPAR Setup](#ibm-i-lpar-setup-for-flght400-pick-either-option-1-or-option-2) |
| ☐ | Attendee table shared | Each attendee has their own library and Dev Port, and only their own `FLGHT4nn` on the library list. | [Option 1, step 8](#8--run-the-setup-for-real), [Option 2, step 8](#8--copy-the-library-if-you-need-a-multi-user-setup) |
| ☐ | Password set (only if attendees use 5250) | Signing in on the 5250 **Sign On** screen works. The password is shared out of band. | [Set a Password](#set-a-password-for-green-screen-sign-on) |
| ☐ | `tn5250` installed (only if attendees use 5250) | **Terminals → 5250** in Bob opens the **Sign On** screen. | [Enable the 5250 Terminal](#enable-the-5250-terminal-install-tn5250-once) |
| ☐ | Node.js 22 installed (Exercise 4 only) | `/QOpenSys/pkgs/lib/nodejs22/bin/node --version` prints `v22.x.x`. | [Install Node.js 22](#install-nodejs-22-required-for-exercise-4-only) |
| ☐ | Understand installed | The Understand dashboard card shows **Installed**. | — |

### Check the Setup with Bob

Bob can run the library, `tn5250` and Node.js 22 checks for you, read-only. Connect Bob to the LPAR in **IBM i Developer** mode, replace `N` in the first line with your number of attendees, and paste this prompt:

```
I have N attendees. Run a read-only check of the FLGHT400 lab setup on this IBM i. Do not install, create, change or delete anything. Do not print or change any password, key or IP address. Run only the commands listed here. If a command prints nothing, append ; echo "rc=$?" and treat rc=0 as success. Do not ask me about that.

1. Libraries. Check FLGHT400, then FLGHT401 through FLGHT4nn, where nn is 400 plus the number of attendees. Use one loop in PASE, not one command per library. For each library, run:
   system "QSYS/CHKOBJ OBJ(QSYS/FLGHT4nn) OBJTYPE(*LIB)"; echo "rc=$?"
   with FLGHT4nn replaced by the library name. rc=0 means the library exists. Any other rc means it is missing. Also check FLGHT499 once as a negative control. It should NOT exist, so a non-zero rc for it is expected and proves the check detects a missing library. FLGHT499 is not part of the result.

2. tn5250. Run:
   /QOpenSys/pkgs/bin/tn5250 --version
   It may print usage text and exit non-zero. That is acceptable. Then run:
   bash -l -c 'echo $PATH'
   PASS only if tn5250 runs and /QOpenSys/pkgs/bin is in the PATH.

3. Node.js 22 (Exercise 4 only). Run:
   /QOpenSys/pkgs/lib/nodejs22/bin/node --version
   PASS only if the output is v22.x.x.

Report each item (1, 2, 3) as PASS or FAIL with a one-line reason. For item 1, name any missing libraries. At the end, list only the failures. If there are none, say so.
```

Notes:
- Run it as the same user the attendees will use. The login-shell PATH check depends on the user profile.
- `tn5250 --version` prints its usage text and exits with a non-zero code. That counts as a pass. It shows the binary runs, not its version number.
- The `FLGHT499` line must show a non-zero rc. If it shows rc=0, do not trust the library result.
- Skip item 3 if you are not running Exercise 4. Skip the `tn5250` part of item 2 if attendees do not use 5250.

#### What the prompt checks and what you still check yourself

| Checklist item | Checked by the prompt | What you still do |
|---|---|---|
| `FLGHT400` and `FLGHT401…FLGHT4nn` exist | Yes, item 1 | Nothing |
| `tn5250` installed | Partly, item 2: the binary runs and `/QOpenSys/pkgs/bin` is in the login-shell PATH | Open **Terminals → 5250** in Bob and confirm the **Sign On** screen appears |
| Node.js 22 installed | Yes, item 3 | Nothing |
| Password set | No | Sign in on the 5250 **Sign On** screen |
| Attendee table shared | No | Confirm each attendee has their own library and Dev Port, and only their own `FLGHT4nn` on the library list |
| Understand installed | No | Check that the Understand dashboard card shows **Installed** |
| Private key delivered and works | No | Run `ssh -i primary_key.pem <myuser>@<myIPaddress>` from your own machine |
| Bob access and **Premium Package for i** | No | Check every attendee in the Bob admin portal |
| LPAR reservation extended | No | Compare the end dates of the two TechZone reservations |

## Learning Resources for IBM i

### Glossary

Short definitions, using the terms as this guide uses them.

| Term | Meaning in this guide |
|---|---|
| **Library** | An IBM i container for objects (programs, files, source). The lab app lives in `FLGHT400` (golden master) and one copy per attendee, `FLGHT401…FLGHT4nn`. |
| **Save file** | An IBM i object that holds a saved copy of a library. `FLGHT400.FILE` is a save file that contains the whole FLIGHT400 application. |
| **IFS** | The Integrated File System, the IBM i's stream-file area (folders and files such as `/home/ITZUSER/builds/ibmi-lab`). Files are deployed here first. |
| **PASE** | The AIX-like shell environment on the IBM i. The setup script and the `yum` installs run in a PASE terminal. |
| **5250** | The traditional green-screen terminal. Bob can open one from the **Terminals** menu. Signing in needs a password. |
| **Library list** | The ordered list of libraries a job searches for objects. Each attendee should have only their own `FLGHT4nn` on it (not `FLGHT400`). |
| **LPAR** | A logical partition, the virtual machine that runs IBM i. In this guide it is the TechZone IBM i VM. |

### Links

- [Getting started with Premium Package for i](https://bmarolleau.github.io/bob-ppi-prompt-guide/content/)
- [IBM i Modernization repo](https://github.com/bmarolleau/IBM-i-Application-Modernization-with-Bob/tree/main)
- [Bob L3 Lab](https://pages.github.ibm.com/cdbienko/bob-ibmi-rpg/)
- [IBM i 101](https://github.com/bmarolleau/ibmi-101/blob/main/IBMi-Complete-Developer-Guide-EN.md)
- [IBM Premium Package for i docs](https://bob.ibm.com/docs/ide/premium-packages/bob-for-i/bob-for-i-index)
- [IBM i quickstart](https://codefori.github.io/docs/quickstart/)
- [Youtube Series](https://www.youtube.com/playlist?list=PL-aWPAFzESiujUvjbTvduM1WduxVvUN9u)

## Email Templates

Instructors can use the following email templates to communicate with workshop attendees:

- **Pre-Workshop Communication:** [Box Link](https://ibm.box.com/s/hral92mdfj2l6fbuiujd8ciohhp0u1ld)
- **Environment & Connection Details:** [Box Link](https://ibm.box.com/s/nc1cnvvfh442j1c3t7mwrx07efa4rh2u)
- **Secure Credential Sharing:** [Box Link](https://ibm.box.com/s/se63fx2rxwd9y9kpfslbw8v4v3hl4o4n)
- **Post-Workshop Feedback Survey:** [Box Link](https://ibm.box.com/s/1xanuz3rjnsj65hhbk6ffx8lqzv7q1zr)