# 🛡️ Cybersecurity Lab Exam — Study Guide & Answer Key

GoPwnIt · GLA University. Two parts: **(1) how to find answers yourself** (learn the skill) and **(2) the answer key** (quick reference). Green = answered on the platform, ⏳/laptop = run on your own machine.

---

## Part 1 — Learn it yourself

### The one idea that unlocks everything
You don't *know* the answers — you *reveal* them. Every question is really: **run the right command, then read the output.** The 3-step loop:
1. **What is it pointing at?** a port, header, file, metadata field, log line? Name the "thing".
2. **What makes it visible?** the matching tool/command (the lab usually prints it in the task).
3. **Read the output, pick the one field.** The answer is a single word/number in the result.

**Free self-check:** the answer box shows one `*` per character of the correct answer. `***` = 3-letter answer. Wrong length = wrong answer.

### Three skills that carry every lab
- **Read output like a table, pick one cell.** Nmap → `PORT STATE SERVICE VERSION`; `/etc/passwd` → `name:x:UID:GID:info:home:shell`.
- **Recognise encodings:** Base64 (`A-Za-z0-9+/`, `=` padding) · Hex (`0-9a-f` pairs) · URL (`%20`). Paste into **CyberChef**.
- **Know where data hides:** EXIF metadata · HTTP headers · hidden dotfiles (`ls -la`) · appended data (`binwalk`) · LSB (`zsteg`) · logs/history · audio spectrogram.

### How to find each answer — lab by lab  (🟢 easy · 🟡 medium · 🔴 tricky)
- **Nmap 🟢** — run the task's command, read the column. SSH was on port 2222, not 22.
- **HTTP 🟡** — `curl -i URL` = status line + headers. Login flow: save the cookie (`curl -c jar.txt -d "user=..&pass=.." URL/login`) and resend it (`curl -b jar.txt URL/admin`). **401=not logged in, 403=logged in but blocked, 200=ok.**
- **SQLi 🔴** — `'` to break it → error names the DB → `' UNION SELECT 1,2,3,4-- -` to find column count → `UNION/**/SELECT` to beat the keyword filter → `sqlite_master` (tables) + `pragma_table_info('t')` (columns). You query the DB's own catalog, never guess table names.
- **Crypto 🟢** — identify transformation, reverse in CyberChef. File hash → `sha256sum file`.
- **Network Forensics 🔴** — open `.pcap`; Statistics→Conversations; Follow TCP Stream (FTP is plaintext → creds visible); File→Export Objects→HTTP (pull the ZIP out); **reuse the FTP password to open the ZIP**; file inside is base64 → decode → flag.
- **PortSwigger 🟡** — `category` param; SQLi / Reflected XSS; XSS fn = `alert`; fixes = parameterized queries / output encoding / least privilege.
- **Phishing 🟢** — concept: urgency + fake sender + bad link.
- **Windows CLI Recon 🟢** — `hostname`, `systeminfo`, `ipconfig /all`, `arp -a`, `netstat -ano`, `tasklist`.
- **FTP 🟡** — `nmap -sV -p2121 IP`; `ftp IP 2121` → login `anonymous`/blank → `ls` → `get file`.
- **Linux01 / Win01 🟡** — download ZIP, `cat`/`grep`/`exiftool` the right file. No hacking, just reading.
- **Stego 🔴** — `exiftool` → base64 → `binwalk` → `zsteg` → Audacity spectrogram (read with your eyes) → chain into the ZIP password → extract token.
- **OSINT 🟡** — read About/Events pages + image EXIF; correlate git commit log with robots.txt Disallow paths → internal FQDN.

### The genuinely hard ones (trick for each)
1. 🔴 **SQLi filter bypass** — `/**/` = a comment SQL reads as a space but the filter misses. "Same meaning, different spelling."
2. 🔴 **Network-forensics cross-evidence** — ZIP password = the FTP password from a *different* protocol.
3. 🔴 **Stego chained password** — `<decoded metadata>!<spectrogram word>`; solve each piece, then join.
4. 🔴 **OSINT FQDN** — subdomain from git commit + path from robots.txt → `subdomain.domain.tld`.
5. 🟡 **HTTP 401 vs 403** — needs real cookie/session handling.
6. 🟡 **Audio spectrogram word** — no command prints it; look at it in Audacity (Spectrogram view).
7. 🟡 **Exact-match graders** — type exactly what the screen shows; use the `*` length hint.

### Google — the HOW yes, the WHAT no
- ✅ Google technique/keywords: "nmap scan all ports", "read spectrogram Audacity", "HTTP 403 vs 401".
- ❌ Don't Google lab data (hostnames, flags, EXIF) — it only exists in your container files.
- Rule: same answer for every student → Google it. Unique to your container → find it in the files.

### Exam-day game plan
1. Concept/command labs first (Phishing, WinCLI, PortSwigger, concept parts of FTP/Nmap) — fast points.
2. Crypto (CyberChef).
3. Read-the-files forensics (Linux01, Win01, OSINT, stego metadata).
4. Multi-step last (SQLi UNION bypass, network-forensics chain, full stego chain).

Don't let one 🔴 eat 30 minutes — note it, move on, come back.

---

## Part 2 — Answer key

### Nmap Basics — 14/16
`up` · `open` · `ssh` · `6` open · `open`/`closed`/`filtered` (80/8081/9000) · `21` · `3` · `ftp`/`ssl/http`/`mysql` (21/443/3306) · title `Nmap Basics Lab Target` · HTTPS port `443`
⏳ nginx version & OS guess need the live target (11 AM–8 PM): `nmap -sV -p443 15.252.148.244`, `sudo nmap -O 15.252.148.244`.

### HTTP Fundamentals — 17/17 ✅
`200` · `404` · `GET` · `http` · `application/json` · `405` · `POST` · `hello` · `application/json` · `401` · `403` · `200` · `Set-Cookie` · `user` · `Windows` · `http-fundamentals-windows.txt` · `custom-response-header-found`

### SQL Injection — 15/16
`no` · `admin` · `4` · *(SQLite error — type what screen shows: `Database error: near "%": syntax error`)* · `4` · `Blocked: suspicious keyword detected.` · `1, 2, 3, 4` · `sqlite_sequence, app_secrets` · `app_secrets` · `id, secret_key, secret_value` · `CTF{uN10n_bYp4ss_th3_f1lt3r_f0r_th3_w1n}` · `remember to rotate the admin password after the CTF` · `GET` · `-- -` · `group_concat` · `false`

### Cryptography — 17/18
`FLAG{base64_1d3nt113d_gla_academy}` · `bGVhcm5fY3J5cHRv` · `FLAG{h3x_b4s1cs}` · `name=cybersecurity&timestamp=27112026` · `FLAG{C3SE4R_1S_FUN_SHIFTING_GLA_NOIDA}` · `FLAG{R0tati0n_m4k3s_1t_h4rd_gla_noida}` · `FLAG{learning_atbash_cipher_gla_noida}` · `25` · `01100110` · `0x61` · `SHA-256` · `encoding` · `64` · `RIJVS` · `ATTACK` · `Hello` · `No`
⏳ file hash: `sha256sum sha_256.txt`.

### Network Forensics — 15/15 ✅
`2` · `FTP, HTTP` · `FTP` · `jdoe` · `Fr0st_B1t3_99` · `230` · `ProFTPD 1.3.6` · `/files/secret_report.zip` · `application/zip` · `secret_report.zip` · `1` · `notes.txt` · `base64` (lowercase!) · `false` · flag `CTF{p4ck3t_f0r3ns1cs_ftw_55a1}`

### Web Security (PortSwigger) — 9/9 ✅
`category` · `SQL Injection` · `unreleased products` · `Reflected XSS` · `alert` · `Yes` · `Parameterized queries` · `Output encoding` · `Least privilege`

### Phishing — 4/5
`Phishing` · `Urgency` · `No` · `Report the email` · *(HTTPS meaning — type your slide's exact wording, ~"the connection is encrypted/secure")*

### Windows CLI Recon — 6/6 ✅
`hostname` · `systeminfo` · `ipconfig /all` · `arp -a` · `netstat -ano` · `tasklist`

### FTP Exploitation — 14/22
`open` · `ftp` · `yes` · `anonymous` · `ftp-anon` · `anonymous` · `welcome.txt` · `read-only` · `curl` · `anonymous authentication` · `no` · `LIST` · `RETR` · `no`
⏳ Rest need a live login: `ftp 13.207.209.153 2121` (user `anonymous`, blank password) → `ls`, `get`.

### Hidden in Plain Sight (stego) — 4/10
`image/jpeg` · `Baseline DCT` · `1.01` · `steghide` (lowercase)
⏳ Rest need the image files: `exiftool image.jpg` (metadata/X-GPI-Id), `steghide extract -sf image.jpg` (hidden file).

---

## Part 3 — Finish on your laptop

### Linux01  (`unzip LINUX01.zip && cd LINUX01`)
| Q | Command |
|---|---|
| Hostname | `cat etc/hostname` |
| Distribution | `cat etc/os-release` |
| UID of secops | `grep ^secops etc/passwd` (3rd field) |
| devadmin shell | `grep ^devadmin etc/passwd` (last field) |
| Hidden file | `ls -la home/secops/` |
| shadow.bak perms | `stat -c '%a' var/backups/shadow.bak` |
| Nightly 02:00 script | `cat etc/crontab` (`0 2 * * *` line) |
| SSH success IP | `grep -i accepted var/log/auth.log` |
| Listening-sockets cmd | `cat home/secops/.bash_history` |
| API token | `cat opt/internal/deploy/keys/api_key.txt` |

### Win01  (unzip, open the `.txt` exports; grep / Select-String)
systeminfo.txt → Host Name & OS build · `net user` / `net localgroup administrators` → users & admins · ipconfig.txt → IPv4 · services export → CorpBackupAgent startup type · security log → **Event 4625 = failed logon** target · scheduled-tasks → DailyDiskCleanup `.bat` · `ConsoleHost_history.txt` → Invoke-WebRequest URL · `Conf_Meeting_Notes.txt` → project code name.

### STEGO01  (`unzip STEGO01.zip`)
`exiftool artifact_survey.jpg` (dims/Artist/UserComment) → `echo '<b64>' | base64 -d` → `binwalk carrier_signal.png` (appended ZIP) → `zsteg carrier_signal.png` (LSB) → Audacity spectrogram on `audio_beacon.wav` → ZIP password = `<decoded>!<spectrogram word>` → unzip → `cat classified_payload.txt`.

### OSINT01  (`unzip OSINT01.zip`)
About page (founding year, HQ city) · Lucas Vance profile (GitHub user) · Events page (summit date + venue) · Marcus Sterling social snapshot (codename) · `exiftool Aethelgard_Annual_Security_Review.pdf` (author) · `exiftool hq_building.jpg` (camera) · Nov 2022 press release (discontinued scanner) · commit log + `robots.txt` Disallow → internal FQDN.

---

*Good luck, Rishabh. You don't need to memorise answers — recognise what each question points at and which tool reveals it. 🍀*
