# Host preservation record

On 2026-11-25 UTC, the existing Windows recovery directory was inventoried
through WSL's 9p mount. The private manifest contains the relative path,
byte size and SHA-256 digest of each of 5,653 regular files. Their total
size was 3,193,133,734 bytes. It recorded 435 duplicate-content groups and
no skipped special entries. The scan took 123.21 seconds. A separate read
of one sampled file matched its manifest digest. The sampled file's access
time was unchanged across the inventory. The manifest and acquisition record
are kept outside this repository with directory mode 0700 and file mode 0600.
Their paths and file-level hashes are disclosed only to the device owner.

Local shell history records creation of the host recovery directory, an
`rsync -a` copy from a previously mounted USB backup directory, and an
`rsync -rnc` checksum comparison. It then records a `sync` command and
later SFTP acquisition into an `AdditionalData` directory. The history has
no timestamps in this region and does not contain the copy or comparison
results. The original source mount is absent now. A previous owner report
described approximately 1.9 GB of checksum-verified camera media, but the
underlying verification log is unavailable in this session. The current
host directory includes more than that media acquisition. This inventory
does not establish that it is a complete backup.

Earlier ramdisk `mount` output showed `/mnt1` and `/mnt2` as journaled HFS
without a read-only flag. They were therefore mounted writable at the
observed time. The data volume also reported `protect` and `noatime`.
No prior mount-state log or device write audit was found, so earlier mount
states and actual writes cannot be reconstructed. No mount state was changed
during this project phase.
