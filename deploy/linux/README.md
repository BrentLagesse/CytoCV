# CytoCV production environment

Use this profile for Linux x86-64 with CPython 3.11.18. The two files in
this directory record the interpreter and 125 package versions tested together.
The root `.python-version` and `requirements.txt` serve the existing local
development and Windows workflows. Installing those older pins in the VM
environment can undo security updates.

## Verify an installation

From the checkout root, use the Python interpreter used by the service.
The inventory check compares the platform, interpreter and every distribution
in the virtual environment. It fails on missing, extra, duplicate or changed
packages. It does not install software, read application secrets or contact
package indexes.

```bash
cyto_cv/bin/python -m pip check
cyto_cv/bin/python deploy/linux/verify_runtime.py
cyto_cv/bin/python cytocv/manage.py check --deploy --fail-level WARNING
cyto_cv/bin/python cytocv/manage.py migrate --check
```

Run the Django checks with the same configuration as the services. Review
warnings about strict mode, login limits, incomplete reCAPTCHA configuration
and segmentation debug output. These checks do not confirm external email,
identity-provider or CAPTCHA delivery.

## Stage upgrades

1. Use a fresh virtual environment and the [VM guide](../../docs/vm-deployment-guide/README.md).
   Keep the previous environment available for rollback. The requirements file
   pins distribution versions. It does not pin wheel hashes or build tools used
   in isolated source builds. The rolling-ball package requires a source build.
2. Run the test suite with isolated SQLite settings and no deployment
   credentials or user media. Run the production settings checks separately.
   A missing weights file skips the real inference test class.
3. With the same weights, image inputs, preprocessing, seed and CPU settings,
   compare the labeled masks, measurements and exports against the deployed
   versions. Compare the label images even when the cell counts match.
   NumPy 1.26.4 and OpenCV 4.10.0.84 are intentional. A newer combination
   changed mask pixels in the validation set.
4. Before cutover, verify backups, review migrations and confirm the worker
   queues are idle. If the virtual environment is a symlink, update the
   read-only mount in every [systemd drop-in](../systemd/README.md).
5. Verify HTTPS, sign-in, an authorized test upload, analysis and export.
   Check every supervised service and the next scheduled maintenance run.
   For a runtime-only rollback restore the previous environment and matching
   service configuration. Handle any schema change using its own rollback plan.

Whenever an upgrade is accepted, update both files together with validation
evidence. Keep hostnames, secrets, database dumps and user data outside Git.
