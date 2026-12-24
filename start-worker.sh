#!/bin/bash
set -eu
umask 077

echo "${0}: starting analysis worker..."
exec python manage.py run_analysis_worker
