# English Animal Username Generator (Python)

Generator username berbahasa Inggris dalam Python yang hanya menghasilkan nama hewan bahasa Inggris (`fox`, `squid`, atau `panda`) tanpa tambahan kata apa pun.

## Fitur
- Hanya menghasilkan nama hewan bahasa Inggris: `fox`, `squid`, atau `panda`
- Tanpa tambahan kata di awal maupun di akhir secara default
- Mendukung gaya format `snake`, `camel`, `kebab`, `flat`, serta opsi `--number` jika ingin menambahkan angka

## Cara Menjalankan

```bash
# Default: 1 username hanya nama hewan (fox, panda, atau squid)
python3 generator.py

# Menghasilkan 5 pilihan acak dari fox/panda/squid
python3 generator.py --count 5

# Dengan gaya CamelCase (Fox, Panda, atau Squid)
python3 generator.py --style camel
```
