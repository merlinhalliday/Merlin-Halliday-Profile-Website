# Operating the portfolio

## GitHub

Use the authenticated GitHub CLI on the development PC. Keep personal tokens off the VPS. Public repositories are fetched over HTTPS at full commit IDs. Set up all five pinned commits before publishing the website branch. Verify that each project workflow reports the `verify` check and the website reports `integration` before requiring them on main.

For automatic proposals, install a GitHub App on the website repository only with contents and pull request write permissions. Configure the repository variable `PORTFOLIO_APP_ID` and the Actions secret `PORTFOLIO_APP_KEY`. The workflow reads public project test results anonymously. The fallback GitHub token requires the repository setting allowing Actions to create pull requests and may require manual approval of the resulting check runs. Never run public PRs on the production Jenkins agent.

## Provisioning

The host uses key-only SSH on TCP 22. Verify the root key from a second terminal and check provider console access before applying the access tasks. Keep the original session open until a fresh key login succeeds. The playbook uses the community.general UFW module. It allows TCP 22, 80 and 443 plus UDP 443 on a standard dual-stack Ubuntu host. Existing UFW exceptions are preserved, so review `ufw status verbose` after provisioning.

Use `--tags access` to apply just the SSH and firewall tasks. Check `sshd -T` for public-key authentication. The Jenkins controller listens on loopback and disables its TCP agent port on startup. The build agent uses WebSocket. After a maintenance reboot check the agent is online, `systemctl --failed`, the website's `/health` and `/observatory/health`.

Target Ubuntu 24.04. Copy the infrastructure directory to an administrative workspace on the VPS. Review the diff before applying it.

```sh
ansible-playbook -i localhost, -c local infra/site.yml --check
ansible-playbook -i localhost, -c local infra/site.yml
```

On a new machine install Ansible first and add `--tags all,bootstrap` to fetch the plugin versions and hashes in plugins.json. Keep Jenkins on loopback. Restore the protected controller configuration or complete first-run admin setup via an SSH tunnel before accepting jobs. The Groovy initializer registers the vps agent, sets zero executors on the built-in node and writes the inbound secret inside the protected Jenkins directory.

After startup copy the controller's remoting jar into /opt/jenkins/agent.jar and provision the secret as /var/lib/buildagent/agent.secret owned by buildagent with mode 0400. Do not put its value in a command or build log. Provision Python 3.12 and Chromium under the agent account.

```sh
runuser -u buildagent -- python3 -m venv /var/lib/buildagent/testenv
runuser -u buildagent -- /var/lib/buildagent/testenv/bin/pip install pytest==9.2.0 playwright==1.66.0
/var/lib/buildagent/testenv/bin/playwright install-deps chromium
runuser -u buildagent -- /var/lib/buildagent/testenv/bin/playwright install chromium --only-shell
systemctl start profile-agent
```

Restore /etc/waid.env, /var/lib/waid/tasks.sqlite and /srv/profile-private from an encrypted backup. Preserve ownership and permissions. Place the public encryption recipient in /etc/profile-backup.pub. The private bundle contains cv.md and the three photos under static. Recompute media.sha256 from approved inputs after changing them. Never use a GitHub PR job to read this directory.

### Updating the CV

Edit the private UTF-8 `cv.md` outside the repository. Start with a role line, a blank line, a `# Name` heading, contact links and an introduction. Use `##` for each section. Single line breaks are preserved. Keep all content suitable for public display.

Copy the file to `/srv/profile-private/cv.md` and refresh its entry in `media.sha256`. Run Jenkins `profile-release` with REHEARSE unchecked and RESTORE empty. Private edits alone do not trigger Git polling. Verify `/cv` and its PDF download. Jenkins renders both from the same Markdown during assembly using Chromium and `ci/cv.css`. Public builds exercise the same renderer with sample text.

## Release and recovery

Import job.xml as profile-release. It starts disabled. Set the next build number above the largest existing release directory. Validate the Jenkinsfile, enable the job after main contains the reviewed pipeline, run a rehearsal first, then promote the retained build. For a first run without parameters use the separate rehearsal job or preconfigure REHEARSE as true before enabling. Check the Jenkins console and test report. Only the merge job may switch production.

- **Rehearse** with REHEARSE selected. Inspect checksums and test results. A failed test leaves the running version alone.
- **Promote or restore** with RESTORE set to a retained build number and REHEARSE off. Verify the build and revision at /health and compare /build with the archived manifest. RESTORE reuses an existing verified directory or reinstalls the archive using its wheels. An older release cannot be selected once both the directory and package are gone.
- **Failure** after activation triggers up to 25 health probes before restoring the prior link. Check the recovery message, the returned build ID, the project pages and the profile service journal. Revert the offending source or pin before the next merge.
- **Retention** protects the current and previous releases and the ten newest numbered packages. Pre-migration releases remain available. Inspect free disk space, Jenkins stage durations, failure history and backup age during maintenance.
- **Drills** run in a temporary directory against a separate port. The simulated 503 tests link switching and HTTP verification, not a production outage. The missing sprite and stuck Islands checks use copies of the release.

## Backup

The 02:15 server cron job snapshots SQLite using its backup API, includes private media, runtime settings and selected service/job definitions, then encrypts with age. The VPS retains two weeks of snapshots. The Windows task MerlinProfileEncryptedBackup runs at 09:00 when available and verifies the remote SHA-256 before replacing that day's local copy. Its installed Python helper is separate from this checkout. The destination is the OneDrive workspace's Merlin encrypted backups directory. Check sync independently.

To recover, use age on a trusted machine with the private key matching the recipient. Keep recovery keys separately backed up. Decrypt into a private temporary location, inspect the archive, run SQLite integrity_check and verify the media hashes. Stop the application before replacing live data. Restore data independently of the code release. Recreate Jenkins access credentials and agent registration separately. This snapshot does not include the Jenkins secret store, historical builds or the original photo library.
