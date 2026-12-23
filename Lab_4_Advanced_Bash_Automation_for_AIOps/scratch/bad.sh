#!/bin/bash
dir=$1
for f in $(ls $dir/*.log); do
  count=`grep -c ERROR $f`
  if [ $count -gt 0 ]; then
    echo "$f has $count errors"
  fi
done
cd $dir
rm -rf $dir/tmp/*
