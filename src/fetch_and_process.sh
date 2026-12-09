#!/bin/bash
echo "Fetching transcriptions from hdr-data-raw"
rm -rf tmp
mkdir -p tmp

cd tmp
curl -f -s -L -O https://github.com/hort-der-republik/hdr-data-raw/archive/refs/heads/main.zip
if [ ! -f main.zip ]; then
    echo "Error: Failed to download ZIP file"
    exit 1
fi

unzip -q -o main.zip
rm main.zip
cd ..

echo "Processing transcriptions..."
uv run python src/make_teiheader.py
