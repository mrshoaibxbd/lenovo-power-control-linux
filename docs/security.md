# Privilege boundary

Use the normal desktop account. The only write request originates from Apply Changes. The frontend passes a fixed operation, a fingerprint of observed controller state and an enumerated mode to the absolute installed helper via pkexec. A fingerprint guards against stale selections. Authorization always comes from PolicyKit.

The action requires administrator authentication for an active local session, denies other sessions and does not keep authorization. The helper runs with /usr/bin/python3 -IS. It skips site initialization, user Python paths, the working directory and Python environment configuration. The package adds a fixed root-owned system module directory. Install native files only via trusted packaging. Never point the module directory at writable application storage.

A nonblocking lock under /run serializes requests. The helper rediscovers controllers, checks supported values and the observed fingerprint, opens the internal target without following a final symlink and compares its inode. It attempts a single write. Readback includes failures and uses up to five observations with brief delays. A partial firmware change is possible even after rejection. No automatic second write or rollback occurs.

Only the desktop PolicyKit agent handles credentials. Exit 126 indicates cancellation. Exit 127 can cover denial, missing authentication infrastructure or an execution failure. The UI reports that ambiguity. A timeout cannot guarantee cancellation of an already elevated process. The helper lock protects against overlapping writes.

The AppImage contains no helper or host policy. A future Flatpak would need scoped UPower access and a separately packaged host service authorizing the actual caller. No general host shell, unrestricted bus or writable sysfs permission is proposed.
