#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
validate.py — 数据完整性校验
=============================

用法:
    python3 scripts/validate.py [--fix]

检查项:
  1. 所有文件均可解析为合法 JSON。
  2. 车型条目:id 唯一、字段齐全、4 语言键齐全。
  3. 车型引用的 segment / body_style / powertrain 必须存在于 motorcycle_classes。
  4. 车型 brand 必须存在于 brands(英文名匹配)。
  5. 品牌 id 唯一;术语 id 唯一;跨市场异名 id 唯一且具有 4 语言主名。
  6. 车型 status 取值限 current / discontinued / concept。
  7. 待核实清单条目编号唯一。

退出码: 0 = 全部通过;1 = 存在错误。

许可: 本仓库整体采用 CC BY-SA 4.0;本脚本额外可按 MIT 使用。
"""
import json
import glob
import os
import re
import sys
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
MODELS_DIR = os.path.join(DATA_DIR, "models")
LANGS = ("en", "zh-CN", "zh-TW", "ja")
VALID_STATUS = ("current", "discontinued", "concept")
OFFICIAL_ORIGIN_HOSTS = {
    # Tai Ling Motor and Suzuki GB motorcycle sites are listed by Global Suzuki.
    "Suzuki": {
        "www.suzuki.co.jp", "www1.suzuki.co.jp", "www.globalsuzuki.com", "www.marutisuzuki.com",
        "www.suzukimotor.com.tw", "bikes.suzuki.co.uk",
    },
    # Qingqi Gixxer records borrow Suzuki's cross-market model name; allow Suzuki's own GIXXER name-origin FAQ for that exact name only.
    "Qingqi": {"www.suzuki.co.jp"},
    "Honda": {"global.honda", "www.honda.co.jp", "www.honda.de"},
    "Yamaha": {"global.yamaha-motor.com", "www.yamaha-motor.co.jp", "cdn2.yamaha-motor.eu", "www.yamaha-motor.eu"},
    "Kawasaki": {"faq.kawasaki-motors.com", "content2.kawasaki.com"},
    "Harley-Davidson": {"www.harley-davidson.com", "h-dmediakit.com"},
    "BMW Motorrad": {"www.bmwgroup.com", "www.press.bmwgroup.com", "support.bmw-motorrad.com"},
    "Triumph": {"www.triumphmotorcycles.com", "triumph-mediakits.com"},
    "Ducati": {"mediahouse.ducati.com", "www.ducati.com"},
    "Aprilia": {"www.aprilia.com", "wide.piaggiogroup.com", "press.piaggiogroup.com"},
    "Moto Guzzi": {"www.motoguzzi.com", "www.piaggiogroup.com", "wide.piaggiogroup.com"},
    "Royal Enfield": {"www.royalenfield.com"},
    "BSA": {"www.bsacompany.co.uk"},
    "Vespa": {"www.piaggiogroup.com", "www.vespa.com"},
    "Bimota": {"www.bimota.com"},
    # Montesa's own model-history/news pages explain the Cota 301RR suffix.
    "Montesa": {"montesa.com"},
    "Can-Am": {"can-am.brp.com"},
    "KYMCO": {"front.kymco.com"},
    "Piaggio": {"www.piaggiogroup.com", "press.piaggiogroup.com", "www.vespa.com", "wide.piaggiogroup.com"},
    "SYM": {"tw.sym-global.com"},
    "Bajaj": {"www.chetak.com"},
    "TVS": {"www.tvsmotor.com"},
    "Benelli": {"www.benelli.com"},
    "Jawa": {"www.jawa.eu"},
    "MV Agusta": {"www.mvagusta.com"},
    "Indian": {"www.indianmotorcycle.com", "www.indianmotorcycle.media"},
    "Energica": {"www.energicamotor.com"},
    "KTM": {"www.ktm.com", "press.ktm.com"},
    "CFMoto": {"www.cfmoto.com"},
    "Niu": {"www.niu.com", "newsroom.niu.com"},
    "Norton": {"www.nortonresurgence.com"},
    "Bultaco": {"www.bultaco.es"},
    # Zero's own manuals are hosted on its media subdomain and define the DSR model designation.
    "Zero": {"media.zeromotorcycles.com"},
}
OFFICIAL_ORIGIN_URL_PREFIXES = {
    # Honda R&D's own technical journal is hosted on J-STAGE; restrict this exception to that journal.
    "Honda": ("https://www.jstage.jst.go.jp/article/hondatechnicalreview/",),
}

_DISCORD = str.maketrans({"ë": "e", "é": "e", "è": "e", "ü": "u", "ç": "c", "ä": "a", "ö": "o", "š": "s", "ß": "ss"})


def normalize_id(s):
    """品牌名 → id 前缀:小写、空格转连字符、去变音符。"""
    return s.strip().lower().replace(" ", "-").translate(_DISCORD)


errors = []
warnings = []


def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        errors.append(f"JSON 解析失败: {os.path.relpath(path, ROOT)} -> {e}")
        return None


def missing_languages(names):
    """返回缺失、非字符串或空白的必需语言键。"""
    if not isinstance(names, dict):
        return list(LANGS)
    return [lang for lang in LANGS if not isinstance(names.get(lang), str) or not names[lang].strip()]


def build_id_sets():
    """收集可引用的 class/body/pt id。"""
    vc = load_json(os.path.join(DATA_DIR, "motorcycle_classes.json"))
    refs = set()
    for section in vc.values():
        if isinstance(section, list):
            for item in section:
                if isinstance(item, dict) and item.get("id"):
                    refs.add(item["id"])
    return refs


def collect_models():
    models = []
    for fname in sorted(os.listdir(MODELS_DIR)):
        if not fname.endswith(".json") or fname == "cross_market.json":
            continue
        data = load_json(os.path.join(MODELS_DIR, fname))
        if data is None:
            continue
        batch = []
        if isinstance(data, dict) and isinstance(data.get("models"), list):
            batch = data["models"]
        elif isinstance(data, list):
            batch = data
        else:
            errors.append(f"车型文件格式错误(需{{models:[...]}}或数组): {fname}")
            continue
        for i, m in enumerate(batch):
            m.setdefault("__srcfile", fname)
            m.setdefault("__srcline", i + 1)
        models.extend(batch)
    return models


def main():
    ref_ids = build_id_sets()
    meta = load_json(os.path.join(DATA_DIR, "meta.json"))
    brands = load_json(os.path.join(DATA_DIR, "brands.json"))
    glossary = load_json(os.path.join(DATA_DIR, "glossary.json"))
    pending = load_json(os.path.join(DATA_DIR, "pending_verification.json"))
    cross = load_json(os.path.join(MODELS_DIR, "cross_market.json"))

    if None in (meta, brands, glossary, pending, cross):
        sys.exit(1)

    # --- 品牌 ---
    brand_ids = set()
    brand_en = {}
    for b in brands:
        if not isinstance(b, dict):
            errors.append(f"品牌条目不是对象: {type(b)}")
            continue
        bid = b.get("id", "?")
        if bid in brand_ids:
            errors.append(f"品牌 id 重复: {bid}")
        brand_ids.add(bid)
        names = b.get("names", {})
        if not isinstance(names, dict):
            errors.append(f"品牌 {bid} names 字段缺失或非对象")
            continue
        brand_en[names.get("en", "").strip().lower()] = bid
        missing = missing_languages(names)
        if missing:
            errors.append(f"品牌 {bid} 缺少语言键: {missing}")

    # --- 术语 ---
    term_ids = set()
    glossary_cat_ids = set()
    for c in glossary.get("categories", []):
        if isinstance(c, dict) and c.get("id"):
            glossary_cat_ids.add(c["id"])
    for t in glossary.get("terms", []):
        if not isinstance(t, dict):
            errors.append(f"术语条目非对象")
            continue
        tid = t.get("id", "?")
        if tid in term_ids:
            errors.append(f"术语 id 重复: {tid}")
        term_ids.add(tid)
        if t.get("category") not in glossary_cat_ids:
            errors.append(f"术语 {tid} 类别无效: {t.get('category')}")
        names = t.get("names", {})
        missing = missing_languages(names)
        if missing:
            errors.append(f"术语 {tid} 缺少语言键: {missing}")

    # --- 跨市场异名 ---
    cm_ids = set()
    if isinstance(cross, list):
        for c in cross:
            if not isinstance(c, dict):
                errors.append(f"跨市场异名条目非对象")
                continue
            cid = c.get("id", "?")
            if cid in cm_ids:
                errors.append(f"跨市场异名 id 重复: {cid}")
            cm_ids.add(cid)
            names = c.get("names", {})
            missing = missing_languages(names)
            if missing:
                errors.append(f"跨市场异名 {cid} 缺少或包含空白语言键: {missing}")
            aliases = c.get("aliases")
            if not isinstance(aliases, dict) or not aliases:
                errors.append(f"跨市场异名 {cid} aliases 字段缺失、非对象或为空")
    else:
        errors.append("cross_market.json 需为数组")

    # --- pending ---
    pv_ids = set()
    if isinstance(pending, dict):
        for it in pending.get("items", []):
            pid = it.get("id") if isinstance(it, dict) else None
            if not pid:
                continue
            if pid in pv_ids:
                errors.append(f"待核实清单 id 重复: {pid}")
            pv_ids.add(pid)

    # --- 车型 ---
    models = collect_models()
    model_ids = set()
    models_by_id = {}
    for m in models:
        src = f"{m.get('__srcfile','?')}#L{m.get('__srcline','?')}"
        # 必填字段
        for fld in ("id", "brand", "names", "segment", "body_style", "powertrain", "status", "verified"):
            if fld not in m:
                errors.append(f"车型缺失字段 {fld}: {src}")
        mid = m.get("id", "?")
        if mid in model_ids:
            errors.append(f"车型 id 重复: {mid} (@ {src})")
        model_ids.add(mid)
        models_by_id[mid] = m
        # brand 必须存在
        bname = m.get("brand", "").strip()
        if bname.lower() not in brand_en:
            warnings.append(f"车型 {mid} brand={bname} 未在 brands.json 英文名列表中找到 (@ {src})")
        # names 四语言
        names = m.get("names", {})
        if not isinstance(names, dict):
            errors.append(f"车型 {mid} names 非对象 (@ {src})")
        else:
            missing = missing_languages(names)
            if missing:
                errors.append(f"车型 {mid} 缺少语言键 {missing} (@ {src})")
        source_url = m.get("source_url")
        if source_url is not None and (
            not isinstance(source_url, str) or not re.fullmatch(r"https?://[^\s]+", source_url)
        ):
            errors.append(f"车型 {mid} source_url 必须是 HTTP(S) URL (@ {src})")
        # segment / body_style / powertrain 引用
        for ref in ("segment", "body_style", "powertrain"):
            v = m.get(ref)
            if v and v not in ref_ids:
                errors.append(f"车型 {mid} {ref}={v} 不在 motorcycle_classes 定义中 (@ {src})")
        # status
        st = m.get("status")
        if st not in VALID_STATUS:
            errors.append(f"车型 {mid} status={st} 非法, 必须是 {VALID_STATUS} (@ {src})")

    # 官方车名释义：只允许可追溯、按车型 ID 精确绑定的人工核验记录。
    # source_language 记录来源网页语言；canonical_name_column 指向名称释义应贴近的本地化名称栏，两者不可混为一谈。
    # 优先选官方释义所解释的原始词形/词根所在栏，而不是恰好提供来源页面的语言栏。
    # 若同一名称在多栏完全相同，按有官方依据的首发/主要命名市场选栏；该市场语言未提供时，以 en 作为共享拉丁字母名称的唯一锚点。
    # 释义正文随界面语言本地化；名称栏无法可靠判定时不收录、不猜。
    origin_entries = []
    origin_paths = sorted(glob.glob(os.path.join(DATA_DIR, "name_origins*.json")))
    if not origin_paths:
        errors.append("缺少 name_origins*.json 车名释义清单")
    for path in origin_paths:
        origins_doc = load_json(path)
        if not isinstance(origins_doc, dict) or not isinstance(origins_doc.get("models"), list):
            errors.append(f"{os.path.basename(path)} 必须包含 models 数组")
        else:
            origin_entries.extend(origins_doc["models"])
    if origin_entries:
        origin_ids = set()
        for origin in origin_entries:
            if not isinstance(origin, dict):
                errors.append("name_origins.json 中的条目必须是对象")
                continue
            mid = origin.get("id", "")
            if not mid or mid in origin_ids:
                errors.append(f"车名释义 ID 缺失或重复: {mid}")
            origin_ids.add(mid)
            model = models_by_id.get(mid)
            if model is None:
                errors.append(f"车名释义引用不存在的车型: {mid}")
            summary = origin.get("summary")
            if not isinstance(summary, dict) or any(
                not isinstance(summary.get(language), str) or not summary[language].strip()
                for language in LANGS
            ):
                errors.append(f"车名释义 {mid} 必须提供四种语言的非空简述")
            if not isinstance(origin.get("source_language"), str) or not re.fullmatch(r"[a-z]{2}(?:-[A-Z]{2})?", origin["source_language"]):
                errors.append(f"车名释义 {mid} 的 source_language 无效")
            canonical_name_column = origin.get("canonical_name_column")
            if canonical_name_column not in LANGS:
                errors.append(f"车名释义 {mid} 的 canonical_name_column 必须是四种名称列之一")
            elif model is not None:
                names = model.get("names")
                canonical_name = names.get(canonical_name_column) if isinstance(names, dict) else None
                if not isinstance(canonical_name, str) or not canonical_name.strip() or canonical_name.strip().lower() in {"—", "-", "n/a"}:
                    errors.append(f"车名释义 {mid} 指向的 {canonical_name_column} 名称列为空或缺失")
                explained_form = origin.get("explained_name_form")
                displayed_form = origin.get("canonical_name_form")
                if displayed_form is not None:
                    if not isinstance(displayed_form, str) or not displayed_form.strip():
                        errors.append(f"车名释义 {mid} 的 canonical_name_form 必须是非空字符串")
                    else:
                        displayed_key = re.sub(r"[\W_]+", "", displayed_form.casefold(), flags=re.UNICODE)
                        name_key = re.sub(r"[\W_]+", "", str(canonical_name or "").casefold(), flags=re.UNICODE)
                        if not displayed_key or displayed_key not in name_key:
                            errors.append(f"车名释义 {mid} 的 canonical_name_form 未出现在目标名称列 {canonical_name_column}")
                if explained_form is not None:
                    if not isinstance(explained_form, str) or not explained_form.strip():
                        errors.append(f"车名释义 {mid} 的 explained_name_form 必须是非空字符串")
                    else:
                        form_key = re.sub(r"[\W_]+", "", explained_form.casefold(), flags=re.UNICODE)
                        name_key = re.sub(r"[\W_]+", "", str(canonical_name or "").casefold(), flags=re.UNICODE)
                        if not form_key or (form_key not in name_key and displayed_form is None):
                            errors.append(f"车名释义 {mid} 的 explained_name_form 未出现在目标名称列 {canonical_name_column}，且没有官方对应的 canonical_name_form")
            if not isinstance(origin.get("source_title"), str) or not origin["source_title"].strip():
                errors.append(f"车名释义 {mid} 缺少 source_title")
            source_url = origin.get("source_url")
            parsed_url = urlparse(source_url) if isinstance(source_url, str) else None
            allowed_hosts = OFFICIAL_ORIGIN_HOSTS.get(model.get("brand"), set()) if model else set()
            allowed_prefixes = OFFICIAL_ORIGIN_URL_PREFIXES.get(model.get("brand"), ()) if model else ()
            if (
                parsed_url is None
                or parsed_url.scheme != "https"
                or (
                    parsed_url.hostname not in allowed_hosts
                    and not any(source_url.startswith(prefix) for prefix in allowed_prefixes)
                )
            ):
                errors.append(f"车名释义 {mid} 的来源必须是该品牌许可的 HTTPS 官方域名")

    # 民间昵称来源与车型引用独立于官方车名由来校验。
    try:
        from build import apply_nicknames
        apply_nicknames(models)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        errors.append(f"民间昵称数据错误: {exc}")

    # --- 结果输出 ---
    print("=" * 60)
    print(f"校验结果: {len(errors)} 错误, {len(warnings)} 警告")
    print(f" - 品牌: {len(brands)}")
    print(f" - 术语: {len(glossary.get('terms',[]))}")
    print(f" - 车型: {len(models)}")
    print(f" - 分类引用ID集大小: {len(ref_ids)}")
    print("=" * 60)
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")
    if errors:
        print("\nErrors:")
        for e in errors:
            print(f"  ✗ {e}")
        sys.exit(1)
    else:
        print("\n✅ 所有校验通过!")
        sys.exit(0)


if __name__ == "__main__":
    main()
