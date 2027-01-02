#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 dirkjink
#
# SPDX-License-Identifier: MIT

# Installs Debian packages on a GitHub runner, with time limits and retries:
# an apt mirror that stalls or is very slow must fail an attempt within minutes
# instead of hanging the job until its timeout. A further attempt keeps what is
# already downloaded. All attempts together take at most 37 minutes, so a job
# that calls this script needs a limit of 45 minutes.

set -euo pipefail

# The runners' repository of Microsoft's packages, which nothing here needs,
# fails now and then (403, "no longer signed"), and with it apt-get update.
sudo rm -f /etc/apt/sources.list.d/microsoft-prod.list /etc/apt/sources.list.d/microsoft-prod.sources

apt_options=(-o Acquire::Retries=3 -o Acquire::http::Timeout=30 -o Acquire::https::Timeout=30)
for attempt in 1 2 3; do
	# Only the download has a time limit: dpkg must not be interrupted.
	if timeout 120 sudo apt-get "${apt_options[@]}" update -qq \
		&& timeout 600 sudo apt-get "${apt_options[@]}" install -y --no-install-recommends --download-only "$@" \
		&& sudo apt-get "${apt_options[@]}" install -y --no-install-recommends "$@"; then
		exit 0
	fi
	echo "apt-get failed (attempt $attempt of 3)" >&2
	sleep 15
done
exit 1
