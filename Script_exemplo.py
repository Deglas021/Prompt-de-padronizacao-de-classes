import os
import shutil
import hashlib
from collections import Counter

# 1. DEFINIÇÃO DE CAMINHOS
source_parent = os.path.abspath("Datasets baixados/Carrier.v1i.yolov8")
output_base = os.path.abspath("Datasets reorganizados/Carrier.v1i.yolov8")

# 2. MAPEAMENTO (Conforme Classes 0-35 e orientações anteriores)
carrier_mapping = {
    0: 1,   # 'Boat' -> vessel [cite: 80]
    1: 3,   # 'Cargo' -> Vessel_cargo [cite: 82]
    2: 4,   # 'Carrier' -> Vessel_roro [cite: 82]
    3: 11,  # 'CoastGuard' -> vessel_patrol [cite: 87]
    4: 2,   # 'Container' -> Vessel_container_ship [cite: 82]
    5: 16,  # 'Navy' -> vessel_military [cite: 88]
    6: 5,   # 'Passenger' -> Vessel_cruise [cite: 84]
    7: 22   # 'Tug' -> Vessel_tugboat [cite: 92]
}

id_to_folder = {
    1: "Vessel", 2: "Vessel_container_ship", 3: "Vessel_cargo",
    4: "Vessel_roro", 5: "Vessel_cruise", 11: "Vessel_patrol",
    16: "Vessel_military", 22: "Vessel_tugboat"
}

def migrate_dominant_class():
    if not os.path.exists(source_parent):
        print(f"Erro: Origem não encontrada: {source_parent}")
        return

    print("Iniciando migração por classe dominante e remapeamento individual...")

    for split in ["train", "valid", "test"]:
        img_src_dir = os.path.join(source_parent, split, "images")
        lbl_src_dir = os.path.join(source_parent, split, "labels")

        if not os.path.exists(img_src_dir): continue

        for file in os.listdir(img_src_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                base_name = os.path.splitext(file)[0]
                label_src = os.path.join(lbl_src_dir, base_name + ".txt")

                if os.path.exists(label_src):
                    with open(label_src, 'r') as f:
                        lines = f.readlines()
                    
                    if not lines: continue

                    # 3. LÓGICA DE CLASSE DOMINANTE
                    # Remapeia todos os IDs da imagem para identificar qual é o mais frequente
                    remapped_ids = []
                    for line in lines:
                        parts = line.split()
                        if parts:
                            old_id = int(parts[0])
                            remapped_ids.append(carrier_mapping.get(old_id, 1))

                    # Define o ID dominante (o que mais aparece) 
                    dominant_id = Counter(remapped_ids).most_common(1)[0][0]
                    dest_folder = id_to_folder.get(dominant_id, "Vessel")

                    # 4. PREPARAÇÃO DO DESTINO (Cria apenas se houver arquivo)
                    short_hash = hashlib.md5(file.encode()).hexdigest()[:12]
                    ext = os.path.splitext(file)[1]
                    new_filename = f"car_dom_{short_hash}{ext}"

                    dest_img_dir = os.path.join(output_base, dest_folder, split, "images")
                    dest_lbl_dir = os.path.join(output_base, dest_folder, split, "labels")
                    
                    os.makedirs(dest_img_dir, exist_ok=True) # Criada apenas no momento do uso
                    os.makedirs(dest_lbl_dir, exist_ok=True)

                    try:
                        # Copia a Imagem
                        shutil.copy2(os.path.join(img_src_dir, file), os.path.join(dest_img_dir, new_filename))

                        # 5. REESCREVE O LABEL (Remapeamento individual preservado)
                        with open(os.path.join(dest_lbl_dir, f"car_dom_{short_hash}.txt"), 'w') as f:
                            for line in lines:
                                parts = line.split()
                                if parts:
                                    old_id_obj = int(parts[0])
                                    new_id_obj = carrier_mapping.get(old_id_obj, 1) # Remapeia cada objeto [cite: 80, 87, 88]
                                    parts[0] = str(new_id_obj)
                                    f.write(" ".join(parts) + "\n")
                                    
                    except Exception as e:
                        print(f"Erro ao processar {file}: {e}")

if __name__ == "__main__":
    migrate_dominant_class()
    print("\nProcesso concluído! Pastas criadas dinamicamente e rótulos preservados.")