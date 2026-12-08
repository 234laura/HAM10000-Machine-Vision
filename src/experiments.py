"""Orquestación de notebooks: train/val hasta autorización de test."""
from pathlib import Path
import json
import time
import numpy as np
import pandas as pd
from ham_project import (CLASSES, environment, finalize, find_previous, image_path, json_save,
                         load_manifests, make_model, metrics, new_run, predict, seed_all,
                         train_model, torch_components, classical_features)


# Abre train/val, verifica el Input y crea un directorio nuevo con entorno, semillas y hashes.
# Ninguna fase experimental ordinaria recibe filas de test mediante load_manifests().
def setup(phase, config, package):
    frames=load_manifests(package)
    root=Path(config["image_root"])
    if not root.is_dir(): raise FileNotFoundError(root)
    for split in ("train","val"):
        for relative in frames[split].image_path.head(3): image_path(root,relative)
    run=new_run(phase)
    json_save(run/"environment.json",environment())
    json_save(run/"manifest_hashes.json",__import__("ham_project").MANIFEST_HASHES)
    seed_all(config.get("seed",42))
    return frames,root,run


# Resume los summary.json de una corrida; quick se rotula como prueba técnica.
def compact_report(run):
    lines=["# Resultados de validación", "", "Modo rápido = prueba técnica, no evidencia científica.", ""]
    for summary in sorted(run.rglob("summary.json")):
        item=json.loads(summary.read_text(encoding="utf-8"))
        lines.append(f"- {summary.parent.name}: {item.get('validation',item)}")
    (run/"resumen.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


# Fija clases minoritarias desde conteos de lesiones de train; melanoma se controla aparte.
def minority_classes(train):
    counts=train.drop_duplicates("lesion_id").dx.value_counts().reindex(CLASSES,fill_value=0)
    chosen=[c for c in CLASSES if c!="mel" and counts[c]<counts.median()]
    return chosen or sorted((c for c in CLASSES if c!="mel"),key=lambda c:counts[c])[:2]


# Aplica los cinco márgenes del plan sobre validación por lesión y tiempo registrado.
# base/candidate son métricas; dirs contienen tablas por clase y runtime; train fija minorías.
def eligible_candidate(base, candidate, base_dir, candidate_dir, train, max_cost_ratio=1.5):
    minor=minority_classes(train)
    def minority_recall(folder):
        tab=pd.read_csv(Path(folder)/"figuras/val_lesion_clases.csv").set_index("class")
        return float(tab.loc[minor,"recall"].mean())
    criteria={
        "macro_f1_gain":candidate["f1_macro"]-base["f1_macro"]>=.01,
        "accuracy_floor":candidate["accuracy"]-base["accuracy"]>=-.01,
        "melanoma_floor":candidate["recall_mel"]-base["recall_mel"]>=-.02,
        "minority_floor":minority_recall(candidate_dir)-minority_recall(base_dir)>=-.02,
    }
    def cost(folder):
        summary=json.loads((Path(folder)/"summary.json").read_text())
        return summary.get("runtime_seconds",summary.get("seconds",0))
    base_cost=cost(base_dir);candidate_cost=cost(candidate_dir)
    criteria["cost_limit"]=(base_cost<=0 or candidate_cost<=max_cost_ratio*base_cost)
    return criteria


# Fase 1: compara RF con color, color+DWT y color+FFT sobre idénticos manifiestos.
# quick reduce muestra y árboles para comprobar funcionamiento; sólo experimental da cifras del informe.
def baseline(config,package):
    from sklearn.ensemble import RandomForestClassifier
    frames,root,run=setup("01_baseline",config,package)
    budget=14 if config["mode"]=="quick" else None
    selected={s:(f.groupby("dx",group_keys=False).head(2).reset_index(drop=True) if budget else f)
              for s,f in frames.items() if f is not None}
    cache={}
    for split,frame in selected.items():
        rows=[]
        for row in frame.itertuples(index=False): rows.append(classical_features(image_path(root,row.image_path)))
        cache[split]=[np.stack([r[j] for r in rows]) for j in range(3)]
        np.savez_compressed(run/f"features_{split}.npz",image_id=frame.image_id.to_numpy(),color=cache[split][0],wavelet=cache[split][1],fourier=cache[split][2])
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,4))
    ax.plot(cache["train"][0].mean(axis=0))
    ax.set(xlabel="Bin RGB (16 por canal)",ylabel="Frecuencia media",title="Histograma medio de train")
    fig.tight_layout();fig.savefig(run/"figuras"/"histograma_rgb_train.png",dpi=150);plt.close(fig)
    results=[]
    for name,parts in (("color",(0,)),("color_wavelet",(0,1)),("color_fourier",(0,2))):
        x=np.concatenate([cache["train"][i] for i in parts],axis=1)
        v=np.concatenate([cache["val"][i] for i in parts],axis=1)
        model=RandomForestClassifier(n_estimators=10 if budget else 200,min_samples_leaf=2,random_state=config.get("seed",42),n_jobs=-1,class_weight="balanced_subsample")
        t0=time.perf_counter();model.fit(x,selected["train"].dx)
        raw=model.predict_proba(v)
        probabilities=np.zeros((len(v),7));probabilities[:,[CLASSES.index(c) for c in model.classes_]]=raw
        directory=run/name;directory.mkdir();(directory/"figuras").mkdir()
        result=metrics(selected["val"],probabilities,directory/"figuras")
        import joblib
        joblib.dump(model,directory/"model.joblib")
        json_save(directory/"summary.json",{"validation":result,"seconds":time.perf_counter()-t0,"features":name})
        results.append({"experiment":name,**result[1]})
    pd.DataFrame(results).to_csv(run/"comparacion.csv",index=False)
    compact_report(run);finalize(run,config);return run


# Fase 2: CNN desde cero, DenseNet121 y EfficientNetV2-S; ConvNeXt sólo si config lo solicita.
# Cada brazo exporta checkpoint y métricas antes de aplicar la regla de selección.
def deep(config,package):
    frames,root,run=setup("02_deep",config,package)
    if config["mode"]=="quick": frames={k:(v.groupby("dx",group_keys=False).head(2).reset_index(drop=True) if v is not None else None) for k,v in frames.items()}
    names=["cnn","densenet121","efficientnet_v2_s"]
    if config.get("convnext",False): names.append("convnext_tiny")
    records=[]
    for name in names:
        directory=run/name;directory.mkdir()
        cfg=dict(config);cfg["epochs"]=1 if config["mode"]=="quick" else config.get("epochs",12)
        if config["mode"]=="quick": cfg["pretrained"]=False
        result=train_model(name,frames,root,directory,cfg,resume=config.get("resume_checkpoints",{}).get(name))
        records.append({"experiment":name,**result[1]})
    pd.DataFrame(records).to_csv(run/"comparacion.csv",index=False)
    base=next(r for r in records if r["experiment"]=="densenet121")
    comparisons={}
    eligible=[base]
    for row in records:
        if row["experiment"] in ("cnn","densenet121"):continue
        checks=eligible_candidate(base,row,run/"densenet121",run/row["experiment"],frames["train"])
        comparisons[row["experiment"]]=checks
        if all(checks.values()): eligible.append(row)
    best=max(eligible,key=lambda r:r["f1_macro"])
    json_save(run/"candidato_validacion.json",best)
    json_save(run/"criterios_seleccion.json",comparisons)
    compact_report(run);finalize(run,config);return run


# Reconstruye el modelo sin descargar pesos y carga el mejor checkpoint de una fase previa.
def load_checkpoint(previous,name,device):
    torch,_,_,_=torch_components()
    path=Path(previous)/name/"best.pt"
    ck=torch.load(path,map_location=device,weights_only=False)
    model=make_model(name,pretrained=False).to(device)
    model.load_state_dict(ck["model"])
    return model


# Fases 3-4: controla raw/hair/clahe y luego fusiona embeddings con un descriptor por brazo.
# El scaler y la regresión logística se ajustan sólo con train; val mide el aporte incremental.
def preprocess_and_fuse(config,package,previous):
    import torch
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    import joblib
    frames,root,run=setup("03_preprocess_fusion",config,package)
    chosen=json.loads((Path(previous)/"candidato_validacion.json").read_text())
    name=chosen["experiment"]
    if config["mode"]=="quick": frames={k:(v.groupby("dx",group_keys=False).head(2).reset_index(drop=True) if v is not None else None) for k,v in frames.items()}
    from PIL import Image
    import matplotlib.pyplot as plt
    from ham_project import preprocessing
    sample=frames["train"].groupby("dx",group_keys=False).head(1)
    fig,axes=plt.subplots(len(sample),3,figsize=(8,2*len(sample)))
    for i,row in enumerate(sample.itertuples(index=False)):
        with Image.open(image_path(root,row.image_path)) as source:
            for j,variant in enumerate(("raw","hair","clahe")):
                image=preprocessing(source,variant);image.thumbnail((180,180))
                axes[i,j].imshow(image);axes[i,j].axis("off")
                axes[i,j].set_title(f"train {row.dx}: {variant}",fontsize=8)
    fig.tight_layout();fig.savefig(run/"figuras"/"preprocesamiento_train.png",dpi=150);plt.close(fig)
    methods=["raw","hair","clahe"]
    records=[]
    for method in methods:
        directory=run/method;directory.mkdir()
        cfg=dict(config);cfg["epochs"]=1 if config["mode"]=="quick" else config.get("epochs",8)
        cfg["pretrained"]=False
        # Inicialización desde backbone previo cuando esté disponible; reentrenamiento comparable.
        cfg["method_source_checkpoint"]=str(Path(previous)/name/"best.pt")
        result=train_model(name,frames,root,directory,cfg,method=method,
                           resume=config.get("resume_checkpoints",{}).get(method))
        records.append({"experiment":method,**result[1]})
    pd.DataFrame(records).to_csv(run/"comparacion_preprocesamiento.csv",index=False)
    baseline=next(r for r in records if r["experiment"]=="raw")
    choices=[baseline];checks={}
    for row in records:
        if row["experiment"]=="raw":continue
        checks[row["experiment"]]=eligible_candidate(baseline,row,run/"raw",run/row["experiment"],frames["train"])
        if all(checks[row["experiment"]].values()):choices.append(row)
    best=max(choices,key=lambda r:r["f1_macro"])["experiment"]
    json_save(run/"criterios_preprocesamiento.json",checks)
    json_save(run/"metodo_validacion.json",{"model":name,"method":best,"source":str(previous)})
    # Extracción de embeddings del modelo elegido, sin acceder a test.
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model=make_model(name,pretrained=False).to(device)
    ck=torch.load(run/best/"best.pt",map_location=device,weights_only=False);model.load_state_dict(ck["model"])
    model.eval();head=model.classifier if name!="cnn" else model[-1]
    embeddings={};desc={}
    for split in ("train","val"):
        frame=frames[split]
        dataset=__import__("ham_project").LesionDataset(frame,root,split,config.get("size",224),best,False)
        loader=torch.utils.data.DataLoader(dataset,batch_size=config.get("batch",24),shuffle=False,num_workers=2)
        collected=[]
        def hook(_,inputs,output): collected.append(inputs[0].detach().cpu().flatten(1).numpy())
        handle=head.register_forward_hook(hook)
        with torch.no_grad():
            for x,_ in loader: model(x.to(device))
        handle.remove();embeddings[split]=np.concatenate(collected)
        features=[classical_features(image_path(root,p)) for p in frame.image_path]
        desc[split]=[np.stack([f[j] for f in features]) for j in range(3)]
        np.savez_compressed(run/f"embeddings_{split}.npz",image_id=frame.image_id.to_numpy(),embedding=embeddings[split],color=desc[split][0],wavelet=desc[split][1],fourier=desc[split][2])
    fusion=[]
    for label,indices in (("embedding",()),("embedding_color",(0,)),("embedding_wavelet",(1,)),("embedding_fourier",(2,))):
        started=time.perf_counter()
        def matrix(split): return np.concatenate([embeddings[split]]+[desc[split][i] for i in indices],axis=1)
        clf=make_pipeline(StandardScaler(),LogisticRegression(max_iter=500,class_weight="balanced",random_state=config.get("seed",42)))
        clf.fit(matrix("train"),frames["train"].dx)
        raw=clf.predict_proba(matrix("val"));p=np.zeros((len(raw),7));p[:,[CLASSES.index(c) for c in clf.classes_]]=raw
        d=run/label;d.mkdir();(d/"figuras").mkdir()
        result=metrics(frames["val"],p,d/"figuras")
        joblib.dump(clf,d/"model.joblib")
        json_save(d/"summary.json",{"validation":result,"features":label,"seconds":time.perf_counter()-started})
        fusion.append({"experiment":label,**result[1]})
    pd.DataFrame(fusion).to_csv(run/"comparacion_fusion.csv",index=False)
    reference=next(r for r in fusion if r["experiment"]=="embedding")
    fusion_checks={}
    for row in fusion:
        if row["experiment"]=="embedding":continue
        fusion_checks[row["experiment"]]=eligible_candidate(reference,row,run/"embedding",run/row["experiment"],frames["train"])
    json_save(run/"criterios_fusion.json",fusion_checks)
    compact_report(run);finalize(run,config);return run


# Fase 5: compara CE natural, CE ponderada, focal y sampler; elige con la regla predefinida.
# Sólo el modo experimental copia el checkpoint ganador a final_model.pt y registra su SHA-256.
def optimize(config,package,previous):
    frames,root,run=setup("04_optimize",config,package)
    selection=json.loads((Path(previous)/"metodo_validacion.json").read_text())
    name=selection["model"];method=selection["method"]
    if config["mode"]=="quick": frames={k:(v.groupby("dx",group_keys=False).head(2).reset_index(drop=True) if v is not None else None) for k,v in frames.items()}
    arms=[("ce","ce",False),("weighted_ce","weighted_ce",False),("focal","focal",False),("balanced_sampler","ce",True)]
    records=[];trial_configs={}
    for label,loss,sampler in arms:
        d=run/label;d.mkdir()
        cfg=dict(config);cfg["epochs"]=1 if config["mode"]=="quick" else config.get("epochs",12)
        cfg["pretrained"]=False
        cfg["method_source_checkpoint"]=str(Path(previous)/method/"best.pt")
        trial_configs[label]=cfg
        result=train_model(name,frames,root,d,cfg,method=method,loss_type=loss,sampler=sampler,
                           resume=config.get("resume_checkpoints",{}).get(label))
        records.append({"experiment":label,**result[1]})
    trials=config.get("extra_trials",[])
    if len(trials)>4: raise ValueError("Máximo cuatro comparaciones adicionales")
    allowed={"lr","backbone_lr","weight_decay","size","batch","unfreeze_epoch"}
    for trial in trials:
        if config["mode"]=="quick": break
        label=trial["label"];parameter=trial["parameter"]
        if parameter not in allowed or label in trial_configs or not label.isidentifier(): raise ValueError(trial)
        cfg=dict(trial_configs["ce"]);cfg[parameter]=trial["value"]
        trial_configs[label]=cfg
        d=run/label;d.mkdir()
        result=train_model(name,frames,root,d,cfg,method=method,loss_type="ce",sampler=False)
        records.append({"experiment":label,**result[1]})
    pd.DataFrame(records).to_csv(run/"comparacion.csv",index=False)
    # Reglas del plan: candidatos deben superar CE con márgenes y costo; si no, conservar CE.
    control=records[0];eligible=[control];checks={}
    for row in records[1:]:
        checks[row["experiment"]]=eligible_candidate(control,row,run/"ce",run/row["experiment"],frames["train"])
        if all(checks[row["experiment"]].values()):eligible.append(row)
    json_save(run/"criterios_seleccion.json",checks)
    winner=max(eligible,key=lambda r:r["f1_macro"])["experiment"]
    if config["mode"]=="quick":
        json_save(run/"NO_CONGELAR_MODO_RAPIDO.json",{"reason":"Prueba técnica, selección inválida"})
    else:
        checkpoint=run/winner/"best.pt"
        freeze={"architecture":name,"method":method,"arm":winner,"checkpoint":"final_model.pt",
                "checkpoint_sha256":__import__("ham_project").sha256(checkpoint),
                "input_size":trial_configs[winner].get("size",224),"class_order":CLASSES,
                "aggregation":"mean_probabilities_then_argmax","selection_unit":"lesion",
                "validation_metrics":next(r for r in records if r["experiment"]==winner),
                "test_evaluated":False,"requires_user_authorization":True}
        import shutil
        shutil.copy2(checkpoint,run/"final_model.pt")
        json_save(run/"FROZEN_MODEL.json",freeze)
    compact_report(run);finalize(run,config);return run


# Fase 5B: CLAHE+sampler desde fase 3, con hiperparámetros y manifiestos de fases 3/5.
# Genera un candidato comparativo sin tocar el checkpoint RAW ya congelado.
def optimize_extended(config, package, phase3, phase5):
    """Fase 5B: CLAHE + sampler, sin modificar el modelo congelado ni leer test."""
    from ham_project import MANIFEST_HASHES, sha256
    import torch
    import matplotlib.pyplot as plt

    phase3, phase5 = Path(phase3), Path(phase5)
    keys = ("seed", "size", "batch", "epochs", "patience", "lr", "backbone_lr",
            "unfreeze_epoch", "weight_decay")
    old3 = json.loads((phase3 / "config.json").read_text(encoding="utf-8"))
    old5 = json.loads((phase5 / "config.json").read_text(encoding="utf-8"))
    if old3.get("mode") != "experimental" or old5.get("mode") != "experimental":
        raise ValueError("Se requieren ZIP experimentales de fases 3 y 5")
    for key in keys:
        if key not in config or config[key] != old3.get(key) or config[key] != old5.get(key):
            raise ValueError(f"Configuración 5B distinta de fases 3/5: {key}")
    for previous in (phase3, phase5):
        hashes = json.loads((previous / "manifest_hashes.json").read_text(encoding="utf-8"))
        if hashes != MANIFEST_HASHES:
            raise AssertionError(f"Manifiestos de origen distintos: {previous}")

    frozen = json.loads((phase5 / "FROZEN_MODEL.json").read_text(encoding="utf-8"))
    if (frozen.get("architecture"), frozen.get("method"), frozen.get("arm"),
        frozen.get("test_evaluated"), frozen.get("aggregation")) != (
        "efficientnet_v2_s", "raw", "balanced_sampler", False,
        "mean_probabilities_then_argmax"):
        raise ValueError("El modelo de referencia no es el congelado esperado de fase 5")
    if tuple(frozen.get("class_order", [])) != CLASSES:
        raise ValueError("Orden de clases incompatible")
    frozen_path = phase5 / "final_model.pt"
    if sha256(frozen_path) != frozen["checkpoint_sha256"] or sha256(phase5 / "balanced_sampler/best.pt") != frozen["checkpoint_sha256"]:
        raise AssertionError("Checkpoint congelado de fase 5 alterado")

    source_path = phase3 / "clahe/best.pt"
    expected = dict(line.strip().split("  ", 1)[::-1] for line in
                    (phase3 / "checksums.sha256").read_text(encoding="utf-8").splitlines()
                    if "  " in line)
    if sha256(source_path) != expected.get("clahe/best.pt"):
        raise AssertionError("Checkpoint CLAHE de fase 3 alterado")
    source = torch.load(source_path, map_location="cpu", weights_only=False)
    if source.get("name") != "efficientnet_v2_s" or source.get("method") != "clahe":
        raise ValueError("Checkpoint fuente no corresponde a EfficientNetV2-S + CLAHE")
    del source

    frames, root, run = setup("04b_optimize_extended", config, package)
    if config["mode"] == "quick":
        frames = {k: (v.groupby("dx", group_keys=False).head(2).reset_index(drop=True)
                      if v is not None else None) for k, v in frames.items()}
    directory = run / "clahe_balanced_sampler"
    directory.mkdir()
    cfg = dict(config)
    cfg["epochs"] = 1 if config["mode"] == "quick" else config["epochs"]
    cfg["pretrained"] = False
    cfg["method_source_checkpoint"] = str(source_path)
    result = train_model("efficientnet_v2_s", frames, root, directory, cfg,
                         method="clahe", loss_type="ce", sampler=True)
    json_save(run / "procedencia.json", {
        "phase3_clahe_best_sha256": sha256(source_path),
        "phase5_frozen_sha256": frozen["checkpoint_sha256"],
        "initialization": "phase3/clahe/best.pt; optimizador y contador de épocas nuevos",
        "training": "CE y sampler balanceado sólo con train; CLAHE por imagen",
        "aggregation": "mean_probabilities_then_argmax", "test_opened": False,
        "prior_frozen_model_unchanged": True})

    if config["mode"] == "experimental":
        references = [
            ("fase3_clahe_ce", phase3 / "clahe"),
            ("fase5_raw_ce", phase5 / "ce"),
            ("fase5_raw_weighted_ce", phase5 / "weighted_ce"),
            ("fase5_raw_focal", phase5 / "focal"),
            ("fase5_raw_balanced_sampler_congelado", phase5 / "balanced_sampler"),
            ("fase5b_clahe_balanced_sampler", directory),
        ]
        rows = []
        for label, folder in references:
            summary = json.loads((folder / "summary.json").read_text(encoding="utf-8"))
            for unit in summary["validation"]:
                rows.append({"experiment": label, **unit,
                             "runtime_seconds": summary.get("runtime_seconds")})
        pd.DataFrame(rows).to_csv(run / "comparacion_unidades.csv", index=False)
        lesion_rows = [row for row in rows if row["unit"] == "lesion"]
        pd.DataFrame(lesion_rows).to_csv(run / "comparacion.csv", index=False)
        by_name = {row["experiment"]: row for row in lesion_rows}
        base = by_name["fase5_raw_balanced_sampler_congelado"]
        candidate = by_name["fase5b_clahe_balanced_sampler"]
        checks = eligible_candidate(base, candidate, phase5 / "balanced_sampler",
                                    directory, frames["train"])
        base_minor = pd.read_csv(phase5 / "balanced_sampler/figuras/val_lesion_clases.csv").set_index("class")
        cand_minor = pd.read_csv(directory / "figuras/val_lesion_clases.csv").set_index("class")
        minor = minority_classes(frames["train"])
        deltas = {key: float(candidate[key] - base[key]) for key in
                  ("f1_macro", "accuracy", "recall_mel")}
        deltas["minority_recall"] = float(cand_minor.loc[minor, "recall"].mean() -
                                           base_minor.loc[minor, "recall"].mean())
        deltas["runtime_ratio"] = float(candidate["runtime_seconds"] / base["runtime_seconds"])
        json_save(run / "criterios_seleccion_5b.json", {
            "control": "fase5_raw_balanced_sampler_congelado",
            "candidate": "fase5b_clahe_balanced_sampler",
            "minority_classes": minor, "criteria": checks, "deltas": deltas,
            "all_recorded_margins_met": all(checks.values()),
            "full_cost_verified": False, "seeds": [config["seed"]],
            "decision": "PENDIENTE_DE_LUNA; no cambia el modelo congelado",
            "caveat": "Una semilla; tiempo registrado de entrenamiento, no costo extremo a extremo"})
        fig, ax = plt.subplots(figsize=(9, 4))
        labels = [r["experiment"] for r in lesion_rows]
        ax.bar(labels, [r["f1_macro"] for r in lesion_rows])
        ax.set(ylabel="Macro-F1 por lesión", title="Validación: referencias y fase 5B", ylim=(0, 1))
        ax.tick_params(axis="x", labelrotation=20)
        fig.tight_layout(); fig.savefig(run / "figuras/comparacion_macro_f1_lesion.png", dpi=150)
        plt.close(fig)
    else:
        json_save(run / "NO_COMPARAR_MODO_RAPIDO.json", {
            "reason": "Muestra parcial y una época; no apto para selección"})
    json_save(run / "CANDIDATO_5B.json", {
        "architecture": "efficientnet_v2_s", "method": "clahe",
        "arm": "balanced_sampler", "checkpoint": "clahe_balanced_sampler/best.pt",
        "checkpoint_sha256": sha256(directory / "best.pt"),
        "input_size": config["size"], "class_order": CLASSES,
        "aggregation": "mean_probabilities_then_argmax", "selection_unit": "lesion",
        "validation_only": True, "frozen_model_unchanged": True,
        "scientific_status": "PENDIENTE_DE_LUNA"})
    compact_report(run)
    finalize(run, config)
    return run


# Fase 6: sólo con autorización explícita; carga el congelado, evalúa test una vez y exporta CI.
# El bootstrap remuestrea lesiones, no imágenes, para respetar la unidad de independencia.
def final_evaluation(config,package,previous):
    if config.get("authorization_token") != "AUTORIZO_EVALUACION_FINAL_FASE_6":
        raise PermissionError("Test sellado. El usuario debe autorizar expresamente fase 6 y activar el token sólo después.")
    import torch
    from ham_project import sha256
    frames=load_manifests(package,allow_test=True)
    frozen=json.loads((Path(previous)/"FROZEN_MODEL.json").read_text(encoding="utf-8"))
    assert frozen["test_evaluated"] is False and sha256(Path(previous)/"final_model.pt")==frozen["checkpoint_sha256"]
    root=Path(config["image_root"])
    run=new_run("05_final")
    device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ck=torch.load(Path(previous)/"final_model.pt",map_location=device,weights_only=False)
    model=make_model(frozen["architecture"],pretrained=False).to(device);model.load_state_dict(ck["model"])
    probs=predict(model,frames["test"],root,device,frozen["input_size"],frozen["method"],config.get("batch",24))
    result=metrics(frames["test"],probs,run/"figuras",prefix="test")
    from sklearn.metrics import accuracy_score, f1_score, recall_score
    lesions=pd.read_csv(run/"figuras/test_predicciones_lesion.csv")
    rng=np.random.default_rng(42);boot=[]
    for _ in range(500):
        sample=lesions.iloc[rng.integers(0,len(lesions),len(lesions))]
        boot.append((accuracy_score(sample.dx,sample.pred),
                     f1_score(sample.dx,sample.pred,labels=CLASSES,average="macro",zero_division=0),
                     recall_score(sample.dx.eq("mel"),sample.pred.eq("mel"),zero_division=0)))
    ci={key:[float(x) for x in np.quantile(np.asarray(boot)[:,j],[.025,.975])]
        for j,key in enumerate(("accuracy_lesion","macro_f1_lesion","recall_melanoma_lesion"))}
    json_save(run/"bootstrap_lesion_95ci.json",{"resamples":500,"seed":42,"intervals":ci})
    json_save(run/"summary.json",{"validation_frozen":frozen,"test":result,"evaluated_once":True})
    compact_report(run);finalize(run,config);return run
