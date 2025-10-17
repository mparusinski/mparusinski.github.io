#!/usr/bin/env nix-shell
#! nix-shell -i bash -p bash
aspell --lang=en check $1
