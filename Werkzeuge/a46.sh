#!/bin/bash
# a46.sh <out> <job> [<job> ...]   job = name|exe|drawmax|replay|frames
out=$1; shift; js=""; for j in "$@"; do js="$js,'$j'"; done
powershell -NoProfile -ExecutionPolicy Bypass -Command "& 'D:\\ZH-Messung\\werkzeuge\\a46-lauf.ps1' -Out '$out' -Jobs @(${js#,})"
