# CytoCV `systemd` Units

The example units supervise four tasks on a Linux host.

- Gunicorn for the web process
- a dedicated upload-preparation worker
- a dedicated analysis worker
- a timer-driven artifact-maintenance sweep

The [shared hardening drop-in](50-cytocv-hardening.conf.example) applies to
each service, including the one started by the timer. The
[Nginx example](../nginx/cytocv.nginx.conf.example) forwards HTTPS traffic
to Gunicorn on loopback.

## Prepare the deployment

1. Work on copies of the examples. Remove the `.example` suffix and replace
   `REPLACE_WITH_DEPLOY_USER` with the deployment account. Adjust the group
   and all absolute paths in both the units and the drop-in. Preserve existing
   host-specific settings when updating a running deployment.
2. Create `cytocv/media` and `cytocv/cache` under the checkout before starting
   services. Give the deployment account exclusive access to both directories
   (mode `0700`) and to the repository's `.env` (mode `0600`). Run
   `collectstatic` outside the service and let Nginx read `cytocv/staticfiles`.
3. The drop-in hides home directories and mounts the checkout read-only.
   The two writable directories above hold shared application data. Each
   service also gets private temporary storage. If `cyto_cv` links to another
   directory under `/home`, add a second `BindReadOnlyPaths=` for the resolved
   environment path. Update this mount in **every service** when switching
   environments. Check the path with `readlink -f cyto_cv` from the checkout.
4. Confirm the installed Gunicorn supports `--no-control-socket` and merge
   any existing `GUNICORN_CMD_ARGS` into the drop-in. The checkout is
   read-only, so Gunicorn must leave the control socket disabled or use a
   separate writable runtime directory.

## Install and verify

Place each rendered service and timer in `/etc/systemd/system/`. Install the
rendered drop-in as `/etc/systemd/system/<unit>.service.d/50-cytocv-hardening.conf`
for `cytocv`, `cytocv-upload-prep-worker`, `cytocv-analysis-worker` and
`cytocv-artifact-maintenance`. Leave the timer itself unchanged. Include
any additional analysis service, such as `cytocv-analysis-worker-2`, in the
drop-in installation, restarts and checks.

Before restarting, check for pending or active uploads and analyses. Let
jobs finish before retiring a legacy combined worker or restarting services.
Keep the old units and environment available until verification succeeds.

```bash
sudo systemd-analyze verify /etc/systemd/system/cytocv*.service /etc/systemd/system/cytocv-artifact-maintenance.timer
sudo systemctl daemon-reload
sudo systemctl enable cytocv
sudo systemctl enable cytocv-upload-prep-worker
sudo systemctl enable cytocv-analysis-worker
sudo systemctl enable cytocv-artifact-maintenance.timer
sudo systemctl restart cytocv
sudo systemctl restart cytocv-upload-prep-worker
sudo systemctl restart cytocv-analysis-worker
sudo systemctl restart cytocv-artifact-maintenance.timer
systemctl list-units --all 'cytocv*'
systemctl show 'cytocv*.service' -p Id -p ProtectSystem -p ProtectHome -p NoNewPrivileges -p Result
systemctl list-timers cytocv-artifact-maintenance.timer
```

Check that the web and worker services stay active and that the next timed
sweep exits successfully. Run `manage.py check --deploy` with the production
environment and verify that a test upload reaches analysis. If startup fails,
restore the previous units, drop-ins and matching environment, reload systemd,
then restart the affected services.

## Notes

- The Django application reads `~/CytoCV/.env` directly, so these units do not
  require an `EnvironmentFile=` entry just to load application settings.
- Keep `CYTOCV_ANALYSIS_EXECUTION_MODE=worker` in the deployed `.env` for
  production analysis.
- The upload-preparation worker runs
  `manage.py run_analysis_worker --job-type upload-preparation --skip-maintenance`
- The analysis worker runs
  `manage.py run_analysis_worker --job-type analysis --skip-maintenance`
- The maintenance timer uses `manage.py run_artifact_maintenance` every 5 minutes.
- The example Gunicorn unit is intentionally set to `--workers 3` for the
  current production VM sizing. Re-evaluate that number if the host changes.
