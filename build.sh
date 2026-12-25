#!/bin/sh
# Builds the library from blood/ into docx_blood/. BLOOD is the Blood compiler (0.0.23), BLOOD_DB its cache folder.
set -e
cd "$(dirname "$0")/blood"
case "$(uname)" in Darwin) end=dylib ;; *) end=so ;; esac
export BLOOD_DB="${BLOOD_DB:-$PWD/../.blood}"
"${BLOOD:-blood}" build dx --emit cdylib -o "../docx_blood/libdx.$end"
