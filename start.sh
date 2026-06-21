#!/bin/bash

cd "C:\Users\kfifel\Documents\Master\S2\ML\project"
pwd = `pwd`

echo "Start the app $pwd"

uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000

read -p "enter ... "