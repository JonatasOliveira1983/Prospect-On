import os
import zipfile

base_dir = r"C:\Users\jonat\Desktop\SD Infinity\Oportunidades"

for root, dirs, files in os.walk(base_dir):
    for f in files:
        fpath = os.path.join(root, f)
        with open(fpath, "rb") as fp:
            header = fp.read(8)
        if header.startswith(b"%PDF"):
            ftype = "PDF"
        elif header.startswith(b"PK\x03\x04"):
            ftype = "ZIP/DOCX/XLSX"
        else:
            ftype = f"UNKNOWN ({header})"
        print(f"[{ftype}] {f} ({os.path.getsize(fpath)} bytes) in {os.path.basename(root)}")
        
        # If ZIP, unpack
        if ftype == "ZIP/DOCX/XLSX":
            try:
                with zipfile.ZipFile(fpath, 'r') as z:
                    print(f"   Conteúdo do ZIP ({len(z.namelist())} arquivos): {z.namelist()[:5]}")
                    # Unpack into subfolder
                    extract_to = os.path.join(root, "arquivos_descompactados")
                    z.extractall(extract_to)
                    print(f"   -> Descompactado em: {extract_to}")
            except Exception as e:
                print(f"   -> Não é zip comum: {e}")
