#!/bin/bash
GAPAT=$1 ./build/morningside --gaps 2>/dev/null | grep "^y "
