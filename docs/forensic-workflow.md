# Evidence preservation

1. Keep the device and original backups as evidence. Work from a stable copy
   or a read-only snapshot, with reports stored outside the evidence root.
2. Inventory the working copy and retain the original manifest privately.
   Paths and digests can disclose identifying information.
3. Verify the copy against the prior manifest. Record tool version, scope,
   time, skipped paths and any differences in the case record.
4. Inspect only authorized backup metadata locally. For a device assessment,
   record kernel, architecture, mount flags and service availability only
   after authenticating to the existing forward. Stop before changing mount
   state or running any hardware-bound verifier.
5. For unresolved recovery, request a preservation-first evaluation from a
   qualified mobile-device forensic lab that can confirm legacy model and
   build support. Ask for written handling, data-retention and return-of-device
   terms and explicit consent before any procedure that changes device state.

Inventory reads can update access times on writable mounts. Use a read-only
copy when those timestamps matter. Apple's forgotten-passcode reset erases
existing data and is unsuitable where preserving that data is the priority.

- [SWGDE mobile evidence preservation and acquisition](https://www.swgde.org/documents/published-complete-listing/18-f-003-2/)
- [Apple reset guidance](https://support.apple.com/en-us/118430)
