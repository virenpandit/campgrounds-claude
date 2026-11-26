#!/bin/bash

for i in `find . -type f -depth 1 -print`; do if [ -f ./git_repo/campgrounds/$i ]; then diff -q $i ./git_repo/campgrounds/$i; fi; done;
