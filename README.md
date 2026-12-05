# Telegram Media Downloader

A privacy-focused desktop app to bulk download media from your Telegram channels and groups.

## Features

- 📢 Search and select channels or groups you are a member of
- Search forum topics and select one or more with checkboxes
- 🗂 Combine file type checkboxes — Photos, Videos, Audio, PDF, Word, Excel, ZIP, or any custom extension
- 🔢 Choose Last 10, 20, 50, 100, All, or a custom limit
- ⚡ Download 1–16 files at once with a remembered parallel-download setting
- 📅 Choose download order — Newest first or Oldest first
- 📁 Browse and select your download folder
- ⏸ Pause, resume, and cancel downloads anytime
- 🔄 Incremental sync — resumes from where you left off
- 📋 Download history log
- 💻 100% local — no server, no cloud, no third party
- 🔒 Direct connection to Telegram's official API

## Requirements

- Python 3.8+
- A Telegram account
- API credentials from [my.telegram.org](https://my.telegram.org/apps)

## Installation

```bash
git clone https://github.com/xndr11xi-dot/Telegram-media-downloader.git
cd Telegram-media-downloader
pip install -r requirements.txt
python main.py
```

When updating an existing installation, install the requirements again using the
same Python environment that launches the app, then restart it. The standard
requirements do not require `cryptg` or a Rust compiler.

### Optional native acceleration

Telethon automatically uses `cryptg` when available. Install it separately in the
same Python environment used to launch the app:

```bash
python -m pip install --upgrade pip
python -m pip install --only-binary=:all: "cryptg>=0.5.2,<0.7"
```

For **macOS with Python 3.11 running in Intel (`x86_64`) mode**, use the available
older prebuilt version instead:

```bash
python -m pip install --only-binary=:all: "cryptg==0.4.0"
```

This version has been manually confirmed to load with the app on that setup.
The architecture of the running Python matters, including when an Apple Silicon
Mac runs Intel Python through Rosetta. Check the Python version and mode with:

```bash
python -c "import platform; print(platform.python_version(), platform.machine())"
```

The `--only-binary=:all:` option uses prebuilt packages; it never compiles source
or requires Rust. If the matching command reports No matching distribution found, skip this optional
step and launch the app normally. Package availability depends on the Python
version, the architecture of the running Python and the macOS version. Upgrading
pip may help it recognize compatible wheels, but cannot supply a missing wheel.
Do not remove the binary-only option to fix that error: a source build requires
a separate Rust/compiler toolchain. [pip's binary-only option](https://pip.pypa.io/en/stable/cli/pip_install/#cmdoption-only-binary)
documents this behavior.

Restart the app after a successful optional installation. Activity → Log reports
the actual transfer backend: cryptg, OpenSSL, or Python fallback. Without cryptg,
Telethon uses OpenSSL if available, otherwise Python. Downloading, sync and the
rolling speed display continue to work with either fallback.

## Getting API Credentials

1. Go to [my.telegram.org](https://my.telegram.org/apps)
2. Log in with your phone number
3. Click **Create Application**
4. Copy your `api_id` and `api_hash`

## Usage

1. Run the app
2. Enter your API ID, API Hash and phone number
3. Click **Login** — enter the OTP sent to your Telegram app
4. Search and select a channel or group in the left panel
5. For forums, select one or more topics. Choose media type checkboxes and how many new files to download per topic (or per regular channel). With Include post discussions enabled, the limit counts channel messages and includes their matching comment media.
6. Click **Start**

## Saved preferences

The app automatically remembers your download folder, media selections, custom
extensions, file limit, parallel downloads, download order and date cutoff. Preferences are stored
privately in the ignored preferences.local.json file beside the application.
Connection details are saved separately when Remember connection details on this
Mac is checked. After a successful login, the API ID, API hash and phone number
are stored as plaintext in .telegram-downloader/credentials.json, with owner-only
file permissions (600) inside a private directory (700). This directory is
excluded from Git. The fields are filled on the next launch; click Log in to
connect. Telegram codes are never saved. Forget saved details removes the file,
clears the fields and disables remembering. Unchecking Remember also removes
previously saved details. Channel and topic selections are chosen after login.

Use Calendar beside the date field to select a day, navigate months, choose
Today or clear the cutoff. The field also accepts YYYY-MM-DD directly. Calendar
dates and the Today shortcut use UTC, matching message-date filtering.

## Download from a message date

Enter an optional date (YYYY-MM-DD, UTC) under Download order. Oldest → Newest
includes messages on or after that date. Newest → Oldest includes messages on
or before it. The entire cutoff day is included in both directions. Leave the
date blank for the usual download behavior. Date-filtered runs use the same
media filters and per-topic limits, and bypass the normal sync checkpoint so
you can revisit older dates.

## Library layout

The wider channel sidebar has a typable dropdown. Open its arrow to browse full
channel names and IDs without typing, or type a title or ID to filter and press
Return to select the first match. The sidebar rows also remain clickable. After
selection, the dropdown restores the full list for browsing the next channel.

The narrower topics column has a typable dropdown and checkboxes. Selecting an
item from the dropdown adds it to the checked topics, then restores the full list.
Use checkboxes to deselect individual topics or Clear to remove all selections.
Typing filters both the dropdown and the checkbox list while preserving hidden
selections. IDs distinguish duplicate titles. Click a group again to retry topic
loading.

Media filters, the file limit and download folder are on the right. Expand
Dates, order & custom types for the calendar, download order and custom extensions.
The current date and order remain visible in the settings summary. Preferences
restore automatically, including settings in the collapsed section.

Drag the vertical dividers to set the width of each section. Widths and window
size are saved automatically and restored on the next launch. Each section has
a minimum width to keep controls accessible. Reset layout restores balanced
section widths and automatic Activity sizing. At 1160 pixels or wider all three columns are visible. Medium windows keep the
sidebar and switch between Topics and Settings. Below 880 pixels, the Channels,
Topics and Settings switch shows one panel at a time. Resizing preserves inputs.
The app follows the system's light or dark appearance.

Login collapses after your channels load and can be reopened with Show login.
Activity opens Downloads, Transfer, Log and History tabs above the footer. Downloads
opens automatically when a run starts. Transfer shows the latest source and file,
received/total bytes, file percentage, average transfer speed and estimated time
remaining for that file. The footer keeps downloaded/skipped counts, active-file
count and combined speed; detailed file metrics stay in Activity. Downloaded/skipped counts cover all selected topics. Unknown file sizes
show size unknown and no ETA. Speed is averaged over the current attempt,
excluding paused time, and resets on retry. All mode scans without a known file
total, so the main progress bar remains animated during scanning. Progress and the
Start / Pause / Cancel controls stay available at the bottom.

Activity has a bounded height so an empty table or long file/source names cannot
take space away from the library panels. Empty Downloads views show a compact
message. Drag the horizontal divider above Activity up or down to change its
height; that preference is remembered. Resizing the window temporarily clamps the
height to protect space for the channel/topic lists and controls. Reset layout
returns to automatic sizing. Automatic sizing stays steady during a run and
compacts the empty view after it finishes.

On short windows, Activity can be temporarily hidden when login fields need the
space; it returns when enough space is available. Opening Activity collapses
login. Narrow windows put the footer buttons on their own row. Long source
headings use a one-line ellipsis, while the selectors retain full names and IDs.
Transfer details scroll within their tab, and settings hints follow the pane width.

## Live downloads and retry failed files

Open **Activity → Downloads** to see **Active files**. Each row shows its source,
filename, received/total bytes, percentage, average speed, file ETA and status.
Unknown sizes show no percentage or ETA. Automatic retry attempts and Telegram
waits appear in the status column. Pause clears each row's speed and ETA while
keeping its byte progress. Completed files leave the active list; the compact
summary and Transfer tab retain the latest overall/file details. The table has
vertical and horizontal scrollbars for many files and narrower windows. Updates
are coalesced to keep parallel transfers responsive.

After a file exhausts its automatic attempts, **Failed files** shows a safe error
reason. A storage failure also records the file that encountered it. Once the run
stops, **Retry failed only** retries the failed records from this app session,
using their original sources, topics/discussions, media/sender/date filters and
destination folders. Changing the current channel or settings does not redirect
these retries. The current Parallel downloads selection still controls concurrency.
The table shows the latest 100 failures; the count and Retry button include all.

Retries fetch only the listed message IDs. They do not scan channel history,
check older posts' discussions, or advance sync checkpoints. Freshly fetched
messages must still match their original scope, filters and media identity.
Unavailable or changed messages stay failed for review. Files already present
are skipped. A later normal run can finish the previous scope and its sync.

Retry and Clear are disabled while a job is active. **Clear failed** removes only
the session's retry records; it does not delete media or reset sync. Closing the
app clears this list. Cancelled transfers, files not yet started and failed source
scans are not added as new failed-file records; use Start download again for
those cases. This list is held in memory and is never written to the repository,
preferences, history or diagnostic logs.

## Repeated videos and size review

**Check repeated videos** is on by default and remembered between launches. It
checks videos before transferring their media, within the same channel/topic and
destination folder. Discussion folders have their own inventory. It does not
scan older Telegram history outside the selected download scope.

- A matching Telegram video document ID and exact byte size can be skipped
  automatically when a previously verified local copy still exists unchanged.
  Deleted, replaced or edited copies cannot prove a duplicate. Parallel transfers
  wait for a matching in-flight file to finish before deciding whether to skip.
- A different or unverified document ID with the **same exact byte size** as an
  existing video is held in **Activity → Downloads → Needs review**, without
  downloading that candidate's media. Equal size alone does not prove identical
  content. Existing videos from before this feature are compared by size; their
  filenames are not used to guess Telegram document IDs.

Needs review shows the candidate's size in bytes and the matching local filename.
Select rows (Command-click or Shift-click on macOS), then choose **Download
selected** to keep those videos too, or **Skip selected** to remember a skip for
those specific messages. Neither action deletes existing files. Download selected
uses each record's original source, filters and folder, even if the current
selection has changed. The current parallel-download setting controls concurrency.
The table shows the latest 100 candidates; resolve rows to expose earlier ones.

Unique videos can continue downloading while candidates await review. Held
candidates count toward a Custom/Last file limit, so review does not broaden that
scope. With post discussions enabled, the limit still counts parent posts.
Candidates waiting for a matching in-flight video are queued separately from
actual transfers. They do not occupy a parallel-download slot or block the scanner
from finding independent files. A free slot is refilled as soon as eligible work
is available, rather than waiting for the current batch to finish. Metadata waiting
behind slow duplicates is bounded, and file limits, Telegram waits, pause/cancel
and the end of a scope still apply.
Waiting for a full download pool is iterative, so long-running transfers do not
build recursive queue calls or exhaust Python's call stack.
Unresolved candidates keep the affected sync checkpoint from advancing. Review
actions themselves never advance sync; run the original scope again after making
your choices to finish its sync safely.

Verified identities and explicit choices are saved privately in
`.telegram-downloader/media-catalog.sqlite3`, with restricted local permissions
and Git ignore rules. The catalog stores file metadata and review choices, never
Telegram credentials, access hashes or file references. It checks local file
metadata without reading video contents. Pending review rows are session-only;
after restarting, rerun the original scope to rebuild them. Explicit choices
persist per message, document ID, size and destination, rather than treating every
equal-size video as identical.

Uncheck the option to use the usual filename-based behavior. This also lets you
reconsider a manually skipped message using a Custom/date scope or reset sync.
Reset saved sync does not clear review choices. No existing duplicate files are
automatically removed, and re-encoded videos with different IDs and sizes are
not identified by these checks.

## Expired media access references

`FileReferenceExpiredError` means a photo/document's temporary Telegram media
reference needs refreshing. It does not establish that the account login expired.
The app refetches only the affected message from its original chat or discussion
peer and retries with the fresh media reference. It verifies the message ID,
media identity, topic/thread, sender/date/media filters, filename and known document
size before using the refreshed message. Deleted, edited or out-of-scope media
stays failed for review, and unfinished sync is retained.

The existing five-attempt limit still applies, including repeated expiration or
refresh failures. Telegram waits and cancellation remain effective. Normal
successful files make no extra refresh requests, and refreshing does not scan
older channel history or unrelated discussions. Partial bytes from an expired
attempt are discarded before a fresh attempt is saved atomically. The Activity
view may show **Refreshing media access**. Diagnostics use
`media_reference_expired`, `media_reference_refreshed` and `media_refresh_rejected`
without recording the actual reference bytes.

If the app also reports **connection lost**, inspect the separate
`telegram_connection_failed` entry: an expired media reference by itself is not
classified as a disconnected client. Reconnect restores the connection; Retry
failed only still fetches only listed failures, while a normal Start continues
the selected topic scope and skips existing files. Reference-refresh guards and
repeated-expiration limits are covered by synthetic photo/video and discussion
tests. On macOS, rerun the affected small scope and check that any reference
refresh occurs without an unnecessary login prompt and that final counts/files
remain correct.

## Recover a Telegram connection

A stopped connection and an expired Telegram login have separate messages.
If a connection fails, completed files remain saved and unfinished source/topic
checkpoints stay unchanged. Use **Reconnect** in the window header, then Start
the original scope again or Retry failed only for listed failures. Start also
checks the connection automatically and repairs a client marked disconnected.
Connection checks are cached briefly; no new checks run for each completed file.
The client does not subscribe to live account updates: this app uses explicit
channel/topic/history requests and manual code/password login. This avoids unused
background update traffic without changing the selected download scope.
Reconnect is unavailable during an active job; cancel or wait for it to stop first.

If Telegram rejects the authorization, the app opens Show login and enables
**Log in** again without a restart. It reuses the same account details held by
the running client when the fields are blank. A confirmed-invalid authorization
key is renewed only when you choose Log in; ordinary network failures do not
reset valid sessions. Telegram may request a new code and a masked two-step
verification password. Codes/passwords are not saved to preferences, connection
details or diagnostic logs. Downloads, sync, failed/review records and private
connection settings are retained. Switching accounts within the same running
client is blocked so existing retry records cannot point at a different account.

Explicit connection checks/reconnects time out after 30 seconds and can be retried.
`InvalidBufferError` is handled as a shared transport failure, so the job drains
its workers instead of independently retrying every affected file on the same
connection. Diagnostics and the safe Activity error label include `transport_code`
when Telethon supplies a recognized numeric code; packet payloads and raw error
text are never copied. Code 429 indicates transport throttling: the app applies a
conservative one-minute reconnect/login cooldown and suggests fewer parallel files.
This interval is an application policy, not a server-provided retry duration.
Premium lifts account media-download speed limits; transport throttling can still
apply. If 429 recurs after the pause, allow a longer quiet period and test with
two parallel downloads before increasing the setting again.
Code 404 can concern a media-server key or packet state; it requests reconnection
without automatically clearing account authorization. Unknown/malformed replies
also use connection recovery. The code alone does not establish an account logout.
Telegram's own in-flight transfer retries may take longer before reporting a
connection failure. Cancel remains available while the initial connection check
is waiting. Diagnostics record safe connection/authentication exception classes
under `telegram_connection_failed` / `telegram_login_required`, without raw errors,
phone numbers, session keys or credentials.

For a macOS GUI check, start a small download scope, disconnect Wi-Fi temporarily,
and check that Cancel remains responsive or wait for the connection-loss message.
Restore Wi-Fi, click Reconnect, then Start/retry. A valid session should reconnect
without another code, completed files should remain, and unfinished files should
be recoverable without closing the app. Keep the same source, filters, date and
scope for that retry. Verify that Reconnect is disabled during an active download
and that the existing progress/CSV controls remain usable. Expired-session and
two-step authentication paths are also covered by synthetic automated tests.

## List exports and smooth download updates

Click **Export…** beside **Channels & groups** to export all loaded channels and
groups. Click **Export…** beside the selected source's heading to export all its
loaded topics. Search text and checked selections do not restrict either list.
Topic export is disabled until discovery succeeds, and regular channels have no
topic list to export. Each export opens a Save dialog for a local UTF-8 CSV that
works with Numbers or Excel. Rows contain full names, stable IDs and source type
(channel export). No credentials, sessions or media are exported, and exporting
does not fetch every source's topics.

Downloaded-topic markers and their saved-date tracking are removed. File completion
performs no saved-topic scans, marker-file reads/writes or topic-list redraws.
Progress, transfer details and Activity log messages are batched for the UI about
ten times per second, with final counts displayed when the run ends. The visible
Activity log retains up to 5,000 lines; a burst exceeding its pending 1,000-message
buffer shows an omission notice and retains the latest messages. Display batching
does not alter media files, failed/review records or sync.

### macOS queue, performance and export checks

1. Use a temporary destination and set Parallel downloads to 5. Include repeated
   videos, equal-size candidates and several different videos in a small test
   scope. Active files should refill freed slots while review candidates stay in
   Needs review; the active count must never exceed 5. A finite file limit can
   legitimately leave fewer active files near its end.
2. Pause/resume and cancel with a duplicate decision pending. No second copy should
   start before the first copy is verified, completed files should remain, and
   unfinished topic/discussion checkpoints should be retained. Re-run to recover.
3. In a small test scope with many photos, keep Activity visible and move/resize
   the window while files finish. Completions should not cause a topic-list redraw
   or a one-second pause for each file. Counts should catch up smoothly and be
   exact at run end. Compare the same scope/settings with Activity hidden too.
4. Export channels/groups, then a forum's topics. Try with a search applied and
   only one topic checked: the CSV should still include all loaded rows and full
   names/IDs. Open it in Numbers/Excel to check Unicode names. Cancel another Save
   dialog and confirm no file is created. Confirm topic export stays disabled
   while loading, after an error, and for a regular channel.

### macOS duplicate-review checks

1. Use a temporary destination and a small, known video. Enable only Videos and
   Check repeated videos. Download a small scope containing two posts that share
   the same Telegram video. One copy should be saved and the repeated ID should
   be logged as skipped. Test with parallel downloads enabled too.
2. To exercise size review with an older library, copy one app-created topic or
   channel folder into a temporary test destination and rename a small video in
   the copied folder to `comparison.mp4`. Select that temporary destination and
   the original source/topic. Use a date/order and small Custom limit that includes
   the known post. The copy has no verified catalog identity in its new folder;
   the candidate should appear in Needs review before transferring media.
3. Check the exact byte size and matching filename. Download selected should save
   the normal message-named video and retain `comparison.mp4`. Repeat in a separate
   temporary folder and choose Skip selected: no new media should be saved.
   Restart and rerun that scope; the selected message's skip should be remembered.
4. With multiple candidates, select only some rows. Only those rows should be
   resolved. Change the current source/path before Download selected and confirm
   it still uses the original destination. Pause, resume and cancel a review
   download; completed files should remain and temporary partial files disappear.
5. Check separate topics and selected-post discussions. A saved video in another
   topic/folder must not cause an automatic cross-folder skip. Leave a candidate
   unresolved, restart, and rerun its original scope: it should return for review.
6. Resize the window and switch Active files / Failed files / Needs review. Review
   actions should appear only in Needs review, stay disabled without a selection
   or during another job, and leave the footer controls accessible. Confirm the
   Check repeated videos preference survives a restart.

### macOS GUI checks

1. Launch this feature branch, log in and download a few small files with 2–4
   parallel downloads. Downloads should open automatically and show independent
   rows. Try wide/short (1280×700), medium (960×760) and narrow (720×700) windows.
   Channel/topic lists and footer controls should retain usable space. Use the
   table scrollbars; an empty view should show a compact message. Drag the divider
   above Activity, restart and confirm its height preference returns. Reset layout
   should restore automatic sizing. Long source headings should not grow vertically.
2. Pause and resume. All active rows should show zero speed/no ETA while paused,
   retain progress and resume normally. Completed rows should leave Active files.
3. In a temporary test destination, use Custom number 1 and a small photo. After
   it downloads, use Finder to move that test photo aside and create a folder with
   exactly the same filename at its old location. Start the same Custom 1 download
   again. The blocked destination should produce a failed row after automatic
   retries. This exercises a file failure without filling a drive or changing
   permissions on personal folders.
4. Rename the blocking test folder. Optionally select another source or folder in
   the app, then click Retry failed only. Only the listed file should be fetched,
   saved to its original destination and removed from Failed files. The main
   sync position should be retained. Check the actual interaction and layout on
   the target Mac.
5. Check a regular channel, multiple forum topics and selected-post discussions.
   Cancel during a run; completed files should remain and partial files disappear.
   Clear failed should leave saved media and sync untouched. Restarting should
   clear the failed list while retaining the normal saved preferences.

## Parallel downloads

Choose **Parallel downloads** in Download settings. The default is **2** files at
once; choose **1** for sequential transfers or up to **16** for more overlap. The app
remembers the selection and locks it while a run is active. Parallelism is across
files, using the same Telegram connection and download quality. It does not split
one file into multiple downloads or create extra sessions.

The maximum is an application guard, not a promise of safe Telegram concurrency.
Telegram's [download API](https://core.telegram.org/api/files) recommends separate
small/large-file parallelism limits per data center, supplied through its client
configuration. This app's selector is a global maximum and does not currently
load those per-server settings automatically. Premium does not make that
parallelism unlimited; use a lower value when transport throttling occurs.
Higher values share the same bandwidth, CPU and destination drive and can lead
to more Telegram-requested waits. Compare the combined speed at different values
to choose a setting for your connection; a higher count does not ensure higher speed.

The queue selects files in the chosen order, but parallel files can finish in a
different order. Each topic retains its own limit. Pending transfers reserve file
limit slots so simultaneous completions cannot exceed a requested file count.
Discussion limits still count parent channel messages, and only those messages'
discussions are read. Existing and already queued files are skipped. The previous
one-second wait after every successful file has been removed.

Activity shows the latest file's bytes, progress and ETA plus the number of active
files and **Combined** speed. Combined measures received media bytes over a rolling
three-second window across all files, including recently completed files and bytes
received again during retries. It updates during network stalls and clears while
paused, waiting for Telegram, cancelled or finished. It is application throughput,
not total network traffic. The individual file's average speed and ETA still cover
the current attempt; there is no ETA for the whole channel.
Pause applies to all transfers; Cancel stops active transfers
and removes their partial files. Sync advances only after the relevant history
scan and transfers succeed. Completed discussions can save their own checkpoint
while another discussion is still downloading or has failed.

Native cryptography can reduce CPU overhead; it cannot guarantee higher network
throughput. [Telethon recommends cryptg](https://docs.telethon.dev/en/stable/quick-references/faq.html#file-download-is-slow-or-sending-files-takes-too-long).
[Telegram Premium](https://telegram.org/faq_premium?setln=en) removes account-side
media speed limits, but the connection, drive and transfer implementation can
still limit throughput. The app parallelizes files, not chunks within one file.

To compare on macOS, launch the updated app after installing requirements and, if
available, the optional accelerator. Open Activity → Log and check the transfer
acceleration line; cryptg (native) confirms the optional package is active,
while OpenSSL (native) identifies Telethon's native fallback. Choose a few large
videos, an empty destination with sufficient free space, and 4 parallel downloads.
Watch Activity → Transfer for at least 20–30 seconds; Combined should settle after
its first three seconds. Repeat with 7 or 8 in another empty destination, keeping
the source and filters the same. For an official-client comparison, download the
same large video in Telegram separately. Pause should show zero immediately;
resume should build a fresh rolling rate. Cancel and retry should preserve saved
files, remove partial files and retain unfinished sync. Topic, discussion and
regular-channel selection behavior is unchanged.

Telegram-requested waits reported by file transfers pause new starts and retries
for the requested duration; Activity reports Waiting for Telegram. Cancel also
interrupts these waits. Retryable errors retain the existing five-attempt limit.

When storage is full (`ENOSPC`, errno 28 on macOS) or a storage quota is exhausted,
the run stops immediately instead of retrying the same files. Other parallel
transfers and outstanding discussion reads are cancelled, and remaining topics
are not started. Activity displays a storage-specific message and clears speed.
Completed files remain in place; unfinished scans retain their previous sync
positions. Partial files are removed when the filesystem permits, with a warning
if cleanup is blocked. Free space on the drive selected in Download folder, then
retry the same scope. A sync reset is not required to recover the missing files.

Speed depends on file sizes, connection, disk/CPU and Telegram's limits, so more
parallel files do not guarantee faster downloads. See the
[Telethon FAQ](https://docs.telethon.dev/en/stable/quick-references/faq.html#file-download-is-slow-or-sending-files-takes-too-long)
for Telegram download performance considerations.

## Private issue diagnostics

The Activity Log remains an on-screen record for the current run. Separate private
diagnostics are now started by `main.py` and persist errors across app restarts.
Open **Activity → Log → Open diagnostics** to reveal the log folder in Finder
(or the platform's file manager).

Startup shows **Application build: ...** in Activity, with the same short code
fingerprint in the `application_started` diagnostic entry's `source_revision`.
It is computed once from runtime source files, without reading personal data or
recording folder paths. This helps confirm which code was loaded after an update
and restart. Inspect the newest `issues.log` for the current run; rotated backups
can contain older failures. Unexpected download stops also show the sanitized
exception type and OS error number in Activity, without raw exception messages.

The files live under `.telegram-downloader/diagnostics/`, which is ignored by Git.
`issues.log` rotates at 256 KiB, keeping three backups (`issues.log.1` through
`.3`), for about 1 MiB total. Directories use mode 700 and files mode 600 on macOS.
No new dependencies, uploads, analytics or external issue reports are added.

Diagnostics cover handled login/topic/sender/download/storage failures, transfer
retries and Telegram waits, plus unhandled Python, GUI callback, background-thread
and asynchronous-task errors. They contain UTC timestamps, fixed event codes,
error types, application source filenames/line numbers, Python/library versions,
generic OS name and limited operational counts. They omit raw exception messages,
traceback source text/locals, full filesystem paths, credentials, phone numbers,
OTPs, session contents, account/channel/sender/message IDs, titles and media names.
Activity text and download history are not copied into these files.

A small private per-run marker tracks whether the window closed normally. The
next launch checks for leftover markers from processes no longer running and
records a notice. Force Quit, shutdown and native crashes can all cause this notice;
it is evidence of an interrupted run, not proof of a particular bug. Forced exits
cannot always execute Python error handlers, so the exact cause may be unavailable.
Live markers from another running instance are left alone. Closing the window
during an active download is recorded separately as an intentional close.

If diagnostic storage cannot be opened, the app continues and displays a local
permissions notice. Logging failures do not expose raw exception contents or
prevent ordinary app use. No diagnostics are initialized merely by importing
modules for tests or other tools.

## Privacy

- All data stays on your machine
- Session files stored locally only
- No analytics, no telemetry, no ads

## Disclaimer

This tool uses the official Telegram API and only works with channels and groups you are already a member of. Use responsibly and in accordance with Telegram's Terms of Service.

## License

MIT License


## Forum topics

For forum-enabled supergroups, choose one or more topics after selecting the group. Topic
names include their IDs so duplicate titles remain distinguishable. Downloads
are saved under a sanitized topic name plus its ID, such as `Photography_12345`,
inside the group folder. History records the topic.
Existing `topic_<id>` folders are renamed on the next download and their sync
checkpoints migrate with them. Files are retained. Later topic-title changes
reuse the existing folder by ID. If multiple folders already share a topic ID,
the app reports a conflict so you can review them before downloading.
Ordinary channels and groups keep their existing behavior.

Topic matching uses Telegram's `forum_topic`, `reply_to_top_id`, and
`reply_to_msg_id` fields. General (ID 1) includes messages without a forum reply
header. Named topics are fetched directly through their reply thread; General uses
group history. Local topic filtering runs before media type and file limits. It never falls back to a
whole-group download when topic loading fails.

Topic sync checkpoints are independent of whole-group checkpoints and of other
topics and media filters. Only a completed All scan advances the checkpoint;
cancelled or failed scans can be retried without skipping unfinished files.

## Download from a specific sender

In Download settings, use the sender field and Find. Enter an @username, a numeric
Telegram sender ID, or a name to search the selected group's members. For multiple
matches, select the intended sender from the dropdown; IDs distinguish duplicate
names. Numeric IDs can be used directly without loading a sender profile.

Only selected sender combines with the chosen topics, media types, file limit,
date and download order. Uncheck it to include Everyone. Sender choices reset
when changing channels/groups. Sender-filtered incremental checkpoints are
independent from Everyone and from other senders; existing matching files in the
same destination are still skipped.

Member-name search depends on Telegram's permissions and may be unavailable.
Username and numeric-ID input provide other ways to choose a sender. Filtering
uses the sender identity attached to the message. Forwards match the account that
posted the forward, and anonymous/channel posts expose their group/channel
identity rather than a hidden person's account. The first run for a new sender
may scan the selected history before subsequent runs resume incrementally.

## Channel post discussions

Select a broadcast channel and enable **Include post discussions** in Download
settings. This remembered option is off by default. It also downloads matching
media from the comments on accessible channel posts, including nested replies
and comments under text-only posts. It never joins a group automatically or
downloads unrelated messages from the linked group. For ordinary groups and
forum topics, replies are already part of their selected history.

Comment media goes inside the channel folder under
`discussions/group_<id>/thread_<id>/`. Channel posts and discussion groups use
different message IDs, so their files and checkpoints stay separate. Album posts
sharing a discussion reuse one thread folder. Filenames use each comment's own
message date. Media types and sender filters apply to the comment itself,
including text-only parents or parents from a different sender. Date restrictions
bound the parent-message window and also filter each comment by its own date.

With discussions enabled, the limit counts **channel messages**, including those
without matching media. For example, **Last 10** with newest-first order processes
the latest ten channel messages and all matching comment media from those messages.
Comment files do not use up the message limit. Existing or filtered-out files do
not extend the window to older posts. Oldest-first order uses the first N messages
in that direction. A date restriction starts the window at that date boundary.
Without discussions, limits retain their usual meaning: the number of new files.

**All new messages** uses the saved channel position and processes discussions
only on channel messages included in that run. It does not recheck older posts for
new replies. To revisit recent discussions, choose a numbered window; to rescan
the whole history, use Reset saved sync and All with no date cutoff. Completed All
scans retain independent discussion checkpoints for each filter, sender and
destination. Numbered or date-restricted runs do not advance unrestricted sync.
Existing files are skipped in every mode.

Posts and their discussions are queued in the selected order; parallel file
transfers can finish in a different order. Comments across all threads are not
globally sorted by date. Activity
reports discussion access failures and retains unfinished sync positions for retry.

## Rescan history and recover missing files

Select a channel or group, then click Reset saved sync at the bottom of the
Channels panel. The confirmation identifies the selected source. This clears
its saved sync positions across all topics, discussions, senders, media filters and destination
folders. Other sources keep their saved positions. Reset is available while idle.

After resetting, choose All, clear the optional date and click Start to rescan
history using the current topic, sender and media selections. Files still present
in the destination are skipped, and missing matching files are downloaded again.
A completed run establishes a new checkpoint. Activity history remains a separate
record of previous runs.

## Security and compatibility

Keep all credentials, OTPs, passwords, sessions, media, configuration and local
state out of Git. `.gitignore` covers these common artifacts; it cannot protect
files forcibly added to Git or arbitrary personal files. Never paste credentials
or session contents into issues, logs, screenshots or test fixtures.

New sessions live in the ignored `.telegram-downloader/` directory, with hashed
account filenames (no plain phone numbers), directory mode 700 and session mode
600 on macOS. Old `session_*.session` files are not automatically imported: sign
in again, and manage/revoke obsolete sessions from Telegram. Never upload them.
API hashes, phone numbers and OTPs are masked; submitted OTPs and completed login
fields are cleared. Raw exception messages are omitted from application logs.

Downloads use stable `<message-id>_<YYYY-MM-DD>.<extension>` filenames, private temporary
files and atomic replacement; interrupted transfers are removed. Group folders
include a sanitized title and group ID, preventing path traversal and same-title
collisions. Existing `<message-id>.<extension>` files in the same folder still count as
already downloaded. New filenames use the Telegram message date in UTC.

Checkpoints include group, topic, media filter and destination. Old checkpoints
are deliberately ignored to avoid carrying forward potentially incomplete scans.
A completed All scan advances sync; failure or cancellation leaves it unchanged.
State/history writes use private files and atomic replacement. Pause and cancel are honored at Telegram's transfer progress callbacks and
between requests/retries. An in-flight request may finish before cancellation
removes its temporary file.

This distribution contains the runtime application and its dependencies. Development
tests, audit tools and review documents are maintained separately and are not
required to run the app. Python 3.11.9, CustomTkinter 5.2.2 and Telethon 1.40/1.45
were used for automated validation; live macOS layout and account checks remain
manual.
