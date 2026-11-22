#!/usr/bin/bash

set -u
# --- valores fijos ---
ROOT="../Data/MURA-v1.1_files"
INPUT_CSV="../Data/mura_v1_1.csv"
OUTPUT_CSV="../Results/mura_v1_1_checked.csv"

# --- redirecciones internas ---
exec < "$INPUT_CSV"
exec > "$OUTPUT_CSV"

# Cabecera: conservarla y añadir la nueva columna
IFS= read -r header || exit 1
printf '%s,checked\n' "$header"

while IFS=, read -r file_id file_name expected_size added_at expected_md5
do
    # Eliminar posibles retornos de carro de Windows
    file_id=${file_id%$'\r'}
    file_name=${file_name%$'\r'}
    expected_size=${expected_size%$'\r'}
    added_at=${added_at%$'\r'}
    expected_md5=${expected_md5%$'\r'}

    # Eliminar comillas exteriores simples si existieran
    file_name=${file_name#\"}
    file_name=${file_name%\"}
    expected_md5=${expected_md5#\"}
    expected_md5=${expected_md5%\"}

    path="$ROOT/$file_name"

    if [[ ! -f "$path" ]]; then
        printf '%s,%s,%s,%s,%s,3\n' \
            "$file_id" "$file_name" "$expected_size" "$added_at" "$expected_md5"
        continue
    fi

    actual_size=$(stat -c '%s' -- "$path")

    if [[ "$actual_size" != "$expected_size" ]]; then
        printf '%s,%s,%s,%s,%s,1\n' \
            "$file_id" "$file_name" "$expected_size" "$added_at" "$expected_md5"
        continue
    fi

    actual_md5=$(
        openssl dgst -md5 -binary -- "$path" |
        base64 -w 0
    )

    if [[ "$actual_md5" != "$expected_md5" ]]; then
        printf '%s,%s,%s,%s,%s,2\n' \
            "$file_id" "$file_name" "$expected_size" "$added_at" "$expected_md5"
    else
        printf '%s,%s,%s,%s,%s,0\n' \
            "$file_id" "$file_name" "$expected_size" "$added_at" "$expected_md5"
    fi
done
