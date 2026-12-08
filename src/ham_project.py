"""HAM10000: utilidades compartidas de fases 1–6. No crea particiones nuevas."""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import time
import zipfile
from pathlib import Path

import numpy as np

CLASSES = ("akiec", "bcc", "bkl", "df", "mel", "nv", "vasc")
SPLITS = ("train", "val", "test")
MANIFEST_HASHES = {
    "manifest_train.csv": "06df1b7ec3e3f5c1ea55fa5bbf9ead40e91bdea460ec567c5389c34385e658e7",
    "manifest_val.csv": "99c405aef386d6b54f17b5dd1fe8d2432e8e4d511bd35202551c83fd8ea70875",
    "manifest_test.csv": "85989684b762481a6f4cfc7c17f914dc716751821b20fd6abac61f4d939bedd6",
}


# Huella de un archivo en bloques: permite verificar manifiestos y checkpoints sin cargarlos en RAM.
def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


# Serializa configuraciones y resultados con Unicode legible; nunca modifica el objeto recibido.
def json_save(path, obj):
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")


# Cada fase escribe en una carpeta UTC+UUID nueva para impedir sobrescrituras de corridas previas.
def new_run(phase, root="/kaggle/working/ham_project"):
    from datetime import datetime, timezone
    import uuid
    p = Path(root) / phase / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "_" + uuid.uuid4().hex[:8])
    p.mkdir(parents=True, exist_ok=False)
    (p / "figuras").mkdir()
    return p


# Empaqueta una carpeta de ejecución completa y ofrece un enlace descargable en Kaggle.
def zip_run(run):
    destination = run.parent / (run.name + ".zip")
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as z:
        for p in sorted(run.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(run))
    try:
        from IPython.display import FileLink, display
        display(FileLink(str(destination)))
    except ImportError:
        print(destination)
    return destination


# Guarda la configuración y SHA-256 de cada artefacto antes de crear el ZIP de salida.
def finalize(run, config):
    json_save(run / "config.json", config)
    files = sorted(p for p in run.rglob("*") if p.is_file() and p.name != "checksums.sha256")
    (run / "checksums.sha256").write_text("".join(f"{sha256(p)}  {p.relative_to(run).as_posix()}\n" for p in files), encoding="utf-8")
    return zip_run(run)


# Localiza exactamente un paquete VM en /kaggle/input; admite archivos sueltos o ZIP.
def find_package():
    candidates = list(Path("/kaggle/input").rglob("ham_project.py"))
    if not candidates:
        candidates = _unpack_inputs("ham_project.py")
    if len(candidates) != 1:
        raise FileNotFoundError(f"Añada exactamente un paquete VM como Input; hallados: {candidates}")
    return candidates[0].parent


# Localiza una salida anterior por un marcador interno único, no por el nombre externo del ZIP.
def find_previous(name):
    matches = list(Path("/kaggle/input").rglob(name))
    if not matches:
        matches = _unpack_inputs(name)
    if len(matches) != 1:
        raise FileNotFoundError(f"Añada exactamente una salida anterior con {name} como Input: {matches}")
    return matches[0].parent


# Extrae ZIP de Input a working tras rechazar rutas que escaparían de la carpeta destino.
def _unpack_inputs(name):
    found=[]
    for archive in Path("/kaggle/input").rglob("*.zip"):
        with zipfile.ZipFile(archive) as z:
            members=[m for m in z.namelist() if Path(m).name==name]
            if not members: continue
            target=Path("/kaggle/working/_vm_inputs")/hashlib.sha256(str(archive).encode()).hexdigest()[:12]
            target.mkdir(parents=True,exist_ok=True)
            for m in z.namelist():
                resolved=(target/m).resolve()
                if not resolved.is_relative_to(target.resolve()): raise ValueError("ZIP contiene ruta insegura")
            z.extractall(target)
            found += [target/m for m in members]
    return found


# Verifica hashes, estructura, conteos y grupos disjuntos. allow_test=False oculta filas de test.
def load_manifests(package, allow_test=False):
    import pandas as pd
    frames = {}
    for split in SPLITS:
        path = Path(package) / f"manifest_{split}.csv"
        if sha256(path) != MANIFEST_HASHES[path.name]:
            raise AssertionError(f"Huella de manifiesto alterada: {path}")
        frame = pd.read_csv(path, dtype=str, keep_default_na=False)
        assert list(frame.columns) == ["image_id", "lesion_id", "dx", "image_path", "split"]
        assert frame["split"].eq(split).all() and frame["image_id"].is_unique
        assert set(frame["dx"]).issubset(CLASSES)
        frames[split] = frame
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        for field in ("image_id", "lesion_id"):
            assert set(frames[a][field]).isdisjoint(frames[b][field]), f"Fuga {field}: {a}/{b}"
    assert tuple(map(len, (frames["train"], frames["val"], frames["test"]))) == (6981, 1514, 1520)
    assert tuple(f["lesion_id"].nunique() for f in frames.values()) == (5229, 1121, 1120)
    assert all(f.groupby("lesion_id")["dx"].nunique().eq(1).all() for f in frames.values())
    if not allow_test:
        frames["test"] = None  # Ningún notebook de fases 1–5 recibe filas de test.
    return frames


# Resuelve una imagen dentro de la raíz del Input y rechaza rutas ausentes o fuera de ella.
def image_path(root, relative):
    root = Path(root).resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        raise FileNotFoundError(f"Imagen fuera del Input o ausente: {path}")
    return path


# Fija RNG de Python, NumPy y Torch; evita el autotuning no determinista de cuDNN.
def seed_all(seed=42):
    random.seed(seed); np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    except ImportError:
        pass


# Registra versiones, CPU y GPU efectivos para interpretar la reproducibilidad de cada corrida.
def environment():
    import platform, importlib.metadata
    d = {"python": platform.python_version(), "cpu_count": os.cpu_count(), "libraries": {}}
    for name in ("numpy", "pandas", "scikit-learn", "Pillow", "PyWavelets", "torch", "torchvision", "opencv-python"):
        try: d["libraries"][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError: d["libraries"][name] = "NO DISPONIBLE"
    try:
        import torch
        d["cuda"] = torch.cuda.is_available()
        d["gpu"] = torch.cuda.get_device_name(0) if torch.cuda.is_available() else None
    except ImportError:
        d["cuda"] = False
    return d


# Promedia probabilidades por lesion_id y sólo después aplica argmax; exige etiqueta única por grupo.
# frame contiene image_id/lesion_id/dx y probabilities tiene N filas × siete clases en CLASSES.
def aggregate_lesions(frame, probabilities):
    import pandas as pd
    probabilities = np.asarray(probabilities, dtype=float)
    assert len(frame) == len(probabilities) and probabilities.shape[1] == len(CLASSES)
    assert np.isfinite(probabilities).all() and np.allclose(probabilities.sum(axis=1), 1, atol=1e-4)
    assert frame.groupby("lesion_id")["dx"].nunique().eq(1).all()
    pcols = ["p_" + c for c in CLASSES]
    tab = pd.DataFrame(probabilities, columns=pcols)
    tab.insert(0, "lesion_id", frame["lesion_id"].to_numpy())
    tab["dx"] = frame["dx"].to_numpy()
    grouped = tab.groupby("lesion_id", sort=True)
    result = grouped[pcols].mean()
    result["dx"] = grouped["dx"].first()
    result["n_images"] = grouped.size()
    result["pred"] = np.asarray(CLASSES)[result[pcols].to_numpy().argmax(axis=1)]
    return result.reset_index()


# Calcula la misma batería por imagen y lesión; out exporta predicciones, clases, matrices y ROC.
# prefix distingue validación de test sin cambiar el procedimiento de agregación.
def metrics(frame, probabilities, out=None, prefix="val"):
    from sklearn.metrics import (accuracy_score, balanced_accuracy_score, precision_recall_fscore_support,
                                 roc_auc_score, confusion_matrix, roc_curve, auc)
    import pandas as pd
    import matplotlib.pyplot as plt
    probabilities = np.asarray(probabilities, dtype=float)
    pred = np.asarray(CLASSES)[probabilities.argmax(axis=1)]
    records = []
    for unit, truth, guess, prob in (
        ("imagen", frame["dx"].to_numpy(), pred, probabilities),
        ("lesion", None, None, None),
    ):
        if unit == "lesion":
            lesions = aggregate_lesions(frame.reset_index(drop=True), probabilities)
            truth = lesions["dx"].to_numpy(); guess = lesions["pred"].to_numpy()
            prob = lesions[["p_" + c for c in CLASSES]].to_numpy()
        p, r, f, s = precision_recall_fscore_support(truth, guess, labels=CLASSES, zero_division=0)
        macro = precision_recall_fscore_support(truth, guess, labels=CLASSES, average="macro", zero_division=0)
        weighted = precision_recall_fscore_support(truth, guess, labels=CLASSES, average="weighted", zero_division=0)
        try: auc_score = float(roc_auc_score(truth, prob, labels=CLASSES, multi_class="ovr", average="macro"))
        except ValueError: auc_score = None
        record = {"unit": unit, "accuracy": accuracy_score(truth, guess),
                  "balanced_accuracy": balanced_accuracy_score(truth, guess),
                  "precision_macro": macro[0], "recall_macro": macro[1], "f1_macro": macro[2],
                  "precision_weighted": weighted[0], "recall_weighted": weighted[1], "f1_weighted": weighted[2],
                  "auc_ovr_macro": auc_score, "recall_mel": r[CLASSES.index("mel")], "support": len(truth)}
        records.append(record)
        if out:
            out = Path(out); out.mkdir(parents=True, exist_ok=True)
            pd.DataFrame({"class": CLASSES, "precision": p, "recall": r, "f1": f, "support": s}).to_csv(out / f"{prefix}_{unit}_clases.csv", index=False)
            cm = confusion_matrix(truth, guess, labels=CLASSES)
            pd.DataFrame(cm, index=CLASSES, columns=CLASSES).to_csv(out / f"{prefix}_{unit}_confusion.csv")
            for normalized, suffix in ((False, "absoluta"), (True, "normalizada")):
                shown = cm / np.maximum(cm.sum(axis=1, keepdims=True), 1) if normalized else cm
                fig, ax = plt.subplots(figsize=(7, 6)); ax.imshow(shown, cmap="Blues")
                ax.set(xticks=range(7), yticks=range(7), xticklabels=CLASSES, yticklabels=CLASSES,
                       xlabel="Predicción", ylabel="Real", title=f"{prefix} {unit}: confusión {suffix}")
                for i in range(7):
                    for j in range(7): ax.text(j, i, f"{shown[i,j]:.2f}" if normalized else str(shown[i,j]), ha="center", va="center", fontsize=7)
                fig.tight_layout(); fig.savefig(out / f"{prefix}_{unit}_confusion_{suffix}.png", dpi=150); plt.close(fig)
            fig, ax = plt.subplots(figsize=(6, 5))
            for j, c in enumerate(CLASSES):
                if len(set(truth == c)) == 2:
                    x, y, _ = roc_curve(truth == c, prob[:, j]); ax.plot(x, y, label=f"{c} AUC={auc(x,y):.3f}")
            ax.plot([0,1],[0,1],"k--"); ax.set(xlabel="FPR",ylabel="TPR",title=f"{prefix} {unit}: ROC OvR")
            ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(out / f"{prefix}_{unit}_roc.png", dpi=150); plt.close(fig)
    if out:
        pd.DataFrame(records).to_csv(Path(out) / f"{prefix}_metricas.csv", index=False)
        pd.DataFrame({"image_id":frame["image_id"],"lesion_id":frame["lesion_id"],"dx":frame["dx"],"pred":pred,
                      **{"p_"+c:probabilities[:,j] for j,c in enumerate(CLASSES)}}).to_csv(Path(out) / f"{prefix}_predicciones.csv", index=False)
        lesions.to_csv(Path(out) / f"{prefix}_predicciones_lesion.csv", index=False)
    return records


# Devuelve tres vectores globales: 48 bins RGB, 7 energías DWT db2 y 4 bandas radiales FFT.
# size fija el redimensionado; no se segmenta la lesión ni se estima un normalizador con test.
def classical_features(path, size=224):
    from PIL import Image
    import pywt
    from scipy.fft import fft2, fftshift
    with Image.open(path) as im:
        rgb = np.asarray(im.convert("RGB").resize((size,size)), dtype=np.float32) / 255
    color = np.concatenate([np.histogram(rgb[:,:,c], bins=16, range=(0,1), density=False)[0]/(size*size) for c in range(3)]).astype(np.float32)
    gray = rgb @ np.array([.299,.587,.114], dtype=np.float32)
    coeffs = pywt.wavedec2(gray, "db2", level=2)
    bands = [coeffs[0]] + [b for triple in coeffs[1:] for b in triple]
    wavelet = np.array([np.mean(b*b) for b in bands], dtype=np.float32)
    spectrum = abs(fftshift(fft2(gray)))**2
    y,x = np.ogrid[:size,:size]; radius = np.sqrt((x-size/2)**2+(y-size/2)**2)
    fourier = np.array([spectrum[(radius>=lo)&(radius<hi)].mean() for lo,hi in ((0,8),(8,24),(24,48),(48,size))],dtype=np.float32)
    fourier = np.log1p(fourier)
    return color,wavelet,fourier


# Importación diferida: la auditoría y el baseline clásico no exigen cargar Torch al importar el módulo.
def torch_components():
    import torch
    from torch import nn
    from torchvision import models, transforms
    return torch,nn,models,transforms


# Construye CNN propia o backbone torchvision y sustituye la cabeza por siete logits.
# pretrained=False se usa al reconstruir un checkpoint; en entrenamiento experimental se cargan pesos ImageNet.
def make_model(name, pretrained=True):
    torch,nn,models,_ = torch_components()
    if name == "cnn":
        model = nn.Sequential(nn.Conv2d(3,32,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),
                              nn.Conv2d(32,64,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),
                              nn.Conv2d(64,128,3,padding=1),nn.ReLU(),nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Linear(128,7))
        return model
    if name == "densenet121":
        model = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT if pretrained else None)
        model.classifier = nn.Linear(model.classifier.in_features,7)
    elif name == "efficientnet_v2_s":
        model = models.efficientnet_v2_s(weights=models.EfficientNet_V2_S_Weights.DEFAULT if pretrained else None)
        model.classifier[-1] = nn.Linear(model.classifier[-1].in_features,7)
    elif name == "convnext_tiny":
        model = models.convnext_tiny(weights=models.ConvNeXt_Tiny_Weights.DEFAULT if pretrained else None)
        model.classifier[-1] = nn.Linear(model.classifier[-1].in_features,7)
    else: raise ValueError(name)
    return model


# raw conserva RGB; hair usa Black Hat+inpainting; clahe ajusta sólo luminancia LAB.
# Los parámetros son fijos por imagen y no se calibran sobre validación ni test.
def preprocessing(image, method):
    import cv2
    rgb = np.asarray(image.convert("RGB"))
    if method in ("hair", "hair_clahe"):
        gray = cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
        hat = cv2.morphologyEx(gray,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
        _,mask = cv2.threshold(hat,18,255,cv2.THRESH_BINARY)
        rgb = cv2.inpaint(rgb,mask,3,cv2.INPAINT_TELEA)
    if method in ("clahe", "hair_clahe"):
        lab = cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB)
        lab[:,:,0] = cv2.createCLAHE(clipLimit=2.0,tileGridSize=(8,8)).apply(lab[:,:,0])
        rgb = cv2.cvtColor(lab,cv2.COLOR_LAB2RGB)
    if method not in ("raw","hair","clahe","hair_clahe"): raise ValueError(method)
    from PIL import Image
    return Image.fromarray(rgb)


# La aserción de split impide aumento estocástico fuera de train; inferencia sólo redimensiona y normaliza.
class LesionDataset:
    def __init__(self, frame, root, split, size=224, method="raw", augmentation=False):
        assert split in ("train","val","test")
        assert not augmentation or split == "train"
        self.frame=frame.reset_index(drop=True);self.root=root;self.size=size;self.method=method
        _,_,_,t=torch_components()
        operations=[t.Resize((size,size))]
        if augmentation: operations += [t.RandomHorizontalFlip(),t.RandomVerticalFlip(),t.RandomRotation(15)]
        operations += [t.ToTensor(),t.Normalize([.485,.456,.406],[.229,.224,.225])]
        self.transform=t.Compose(operations)
    def __len__(self):return len(self.frame)
    def __getitem__(self,i):
        from PIL import Image
        row=self.frame.iloc[i]
        with Image.open(image_path(self.root,row.image_path)) as im:
            x=self.transform(preprocessing(im,self.method))
        return x,CLASSES.index(row.dx)


# Predice probabilidades softmax en el orden CLASSES, sin shuffle ni gradientes.
# frame define el subconjunto; root resuelve imágenes y method reproduce el preprocesamiento entrenado.
def predict(model, frame, root, device, size=224, method="raw", batch=24):
    torch,_,_,_=torch_components()
    ds=LesionDataset(frame,root,"val",size,method)
    loader=torch.utils.data.DataLoader(ds,batch_size=batch,shuffle=False,num_workers=2,pin_memory=device.type=="cuda")
    model.eval();allp=[]
    with torch.no_grad():
        for x,_ in loader:
            with torch.autocast(device_type="cuda",enabled=device.type=="cuda"):
                logits=model(x.to(device))
            allp.append(logits.float().softmax(1).cpu().numpy())
    return np.concatenate(allp)


# Entrena sólo con frames['train']; usa val para early stopping por macro-F1 de lesión.
# method selecciona raw/hair/clahe; loss_type elige CE, CE ponderada o focal; sampler balancea train.
# resume reanuda un checkpoint compatible. Guarda best/last, historial, métricas y figuras en out.
def train_model(name, frames, root, out, config, *, method="raw", loss_type="ce", sampler=False, resume=None):
    import torch
    from torch import nn
    from sklearn.metrics import f1_score
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    seed_all(config.get("seed",42))
    pretrained=name!="cnn" and config.get("pretrained",True)
    try: model=make_model(name,pretrained=pretrained).to(device)
    except Exception as e: raise RuntimeError("Pesos preentrenados no disponibles. Añada weights como Input/cache o habilite Internet en Kaggle; no cambiar a pesos aleatorios silenciosamente.") from e
    if config.get("method_source_checkpoint"):
        source=torch.load(config["method_source_checkpoint"],map_location=device,weights_only=False)
        if source["name"]!=name: raise ValueError("Backbone fuente incompatible")
        model.load_state_dict(source["model"])
    if name!="cnn":
        for p in model.parameters():p.requires_grad=False
        head = model.classifier
        for p in head.parameters():p.requires_grad=True
    opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=config.get("lr",3e-4),weight_decay=config.get("weight_decay",1e-4))
    def unfreeze_optimizer():
        for p in model.parameters(): p.requires_grad=True
        return torch.optim.AdamW([{"params":model.classifier.parameters(),"lr":config.get("lr",3e-4)},
                                  {"params":[p for n,p in model.named_parameters() if not n.startswith("classifier.")],
                                   "lr":config.get("backbone_lr",1e-5)}],weight_decay=config.get("weight_decay",1e-4))
    scaler=torch.amp.GradScaler("cuda",enabled=device.type=="cuda")
    start_epoch=0; best=-1; history=[]
    if resume:
        checkpoint=torch.load(resume,map_location=device,weights_only=False)
        assert checkpoint["name"]==name and checkpoint["method"]==method and checkpoint["loss_type"]==loss_type
        model.load_state_dict(checkpoint["model"])
        start_epoch=checkpoint["epoch"]+1;best=checkpoint["best"];history=checkpoint["history"]
        if name!="cnn" and start_epoch>config.get("unfreeze_epoch",2): opt=unfreeze_optimizer()
        opt.load_state_dict(checkpoint["optimizer"])
    train=frames["train"];val=frames["val"]
    ds=LesionDataset(train,root,"train",config.get("size",224),method,augmentation=True)
    weights=None
    if sampler:
        lesion_counts=train.drop_duplicates("lesion_id")["dx"].value_counts()
        image_counts=train.groupby("lesion_id")["image_id"].transform("count")
        w=np.array([1/(lesion_counts[d]*n) for d,n in zip(train.dx,image_counts)],dtype=float)
        weights=torch.utils.data.WeightedRandomSampler(w,len(train),replacement=True)
    loader=torch.utils.data.DataLoader(ds,batch_size=config.get("batch",24),shuffle=weights is None,sampler=weights,num_workers=2,pin_memory=device.type=="cuda")
    class_counts=train.drop_duplicates("lesion_id")["dx"].value_counts()
    cw=torch.tensor([1/max(class_counts.get(c,0),1) for c in CLASSES],dtype=torch.float32,device=device)
    cw=(cw/cw.mean()).clamp(max=5)
    criterion=nn.CrossEntropyLoss(weight=cw if loss_type=="weighted_ce" else None)
    def loss_fn(logits,y):
        if loss_type=="focal":
            ce=nn.functional.cross_entropy(logits,y,reduction="none")
            return (((1-torch.exp(-ce))**2)*ce).mean()
        return criterion(logits,y)
    best_path=Path(out)/"best.pt";last_path=Path(out)/"last.pt"
    if resume:
        prior_best=Path(resume).with_name("best.pt")
        if prior_best.is_file(): shutil.copy2(prior_best,best_path)
    patience=config.get("patience",4); stale=0
    for epoch in range(start_epoch,config.get("epochs",12)):
        if epoch==config.get("unfreeze_epoch",2) and name!="cnn":
            opt=unfreeze_optimizer()
        model.train();running=0; t0=time.perf_counter()
        for x,y in loader:
            x=x.to(device);y=y.to(device);opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type="cuda",enabled=device.type=="cuda"):
                logits=model(x);loss=loss_fn(logits,y)
            if not torch.isfinite(loss): raise FloatingPointError("Loss no finita")
            scaler.scale(loss).backward();scaler.step(opt);scaler.update();running+=float(loss)*len(y)
        probs=predict(model,val,root,device,config.get("size",224),method,config.get("batch",24))
        lesion=aggregate_lesions(val,probs)
        score=f1_score(lesion.dx,lesion.pred,labels=CLASSES,average="macro",zero_division=0)
        record={"epoch":epoch,"train_loss":running/len(train),"val_macro_f1_lesion":score,"seconds":time.perf_counter()-t0,
                "max_gpu_mb":torch.cuda.max_memory_allocated()/2**20 if device.type=="cuda" else 0}
        history.append(record);json_save(Path(out)/"history.json",history)
        payload={"name":name,"method":method,"loss_type":loss_type,"model":model.state_dict(),"optimizer":opt.state_dict(),
                 "epoch":epoch,"best":max(best,score),"history":history,"config":config}
        torch.save(payload,last_path)
        if score>best:
            best=score;stale=0;torch.save(payload,best_path)
        else:stale+=1
        print(record)
        if stale>=patience:break
    model.load_state_dict(torch.load(best_path,map_location=device,weights_only=False)["model"])
    import matplotlib.pyplot as plt
    (Path(out)/"figuras").mkdir(exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(10,4))
    axes[0].plot([h["epoch"] for h in history],[h["train_loss"] for h in history],marker="o")
    axes[0].set(xlabel="Época",ylabel="Entropía / pérdida",title="Entrenamiento")
    axes[1].plot([h["epoch"] for h in history],[h["val_macro_f1_lesion"] for h in history],marker="o")
    axes[1].set(xlabel="Época",ylabel="Macro-F1 por lesión",title="Validación")
    fig.tight_layout();fig.savefig(Path(out)/"figuras"/"curvas_entrenamiento.png",dpi=150);plt.close(fig)
    probs=predict(model,val,root,device,config.get("size",224),method,config.get("batch",24))
    result=metrics(val,probs,Path(out)/"figuras",prefix="val")
    json_save(Path(out)/"summary.json",{"name":name,"method":method,"loss_type":loss_type,"validation":result,"best_f1":best,
                                         "parameters":sum(p.numel() for p in model.parameters()),"runtime_seconds":sum(h["seconds"] for h in history)})
    del model
    if device.type=="cuda":torch.cuda.empty_cache()
    return result
