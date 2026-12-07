#!/usr/bin/env bash
# Extract Ubuntu packages into a private cache;do not install or start a system service.
set -euo pipefail
runtime_dir=/home/duan/.cache/learning-os-runtime/redis-review
mkdir -p "$runtime_dir"
cd "$runtime_dir"
mkdir -p lists/partial cache/archives/partial
# Existing system indexes can reference removed package versions. Refresh only
# this user-owned index/cache directory;leave the machine's APT state untouched.
apt_options=(-o "Dir::State::Lists=$runtime_dir/lists" -o "Dir::Cache=$runtime_dir/cache")
apt-get "${apt_options[@]}" update
apt-get "${apt_options[@]}" download redis-server redis-tools libjemalloc2 liblua5.1-0 liblzf1 libatomic1
for package_file in ./*.deb; do
  dpkg-deb -x "$package_file" files
done
export LD_LIBRARY_PATH="$runtime_dir/files/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
files/usr/bin/redis-server --version
