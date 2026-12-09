"""分层配置：默认值 → 实验配置文件 → 命令行覆盖，合成后“落盘 + 打哈希”（配套第 25 章 25.5A 节）。

为什么：论文里的每个数字都应能回答“当时用的是哪组参数”。
合成后的完整配置写进 run 目录，再算一个短哈希写进日志，后面核对只需比较哈希。
只用标准库（配置用 JSON；你用 YAML/Hydra 也是同样的思路）。
运行：python config_layers.py
"""
import copy, hashlib, json, os, sys, tempfile

DEFAULTS = {"seed": 0, "grasp": {"approach_cm": 15, "max_speed": 0.05, "timeout_s": 20},
            "success": {"lift_cm": 5, "hold_s": 3}}


def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def parse_overrides(items):
    """['grasp.max_speed=0.03', 'seed=7'] → 嵌套字典；值按 JSON 解析，失败则当字符串。"""
    out = {}
    for it in items:
        key, _, raw = it.partition("=")
        try:
            val = json.loads(raw)
        except json.JSONDecodeError:
            val = raw
        cur = out
        parts = key.split(".")
        for p in parts[:-1]:
            cur = cur.setdefault(p, {})
        cur[parts[-1]] = val
    return out


def unknown_keys(cfg, ref, prefix=""):
    """覆盖里出现了默认配置没有的键（多半是拼写错误）就报出来。"""
    bad = []
    for k, v in cfg.items():
        path = prefix + k
        if k not in ref:
            bad.append(path)
        elif isinstance(v, dict) and isinstance(ref[k], dict):
            bad += unknown_keys(v, ref[k], path + ".")
    return bad


def resolve(exp_path, cli_items):
    cfg = DEFAULTS
    if exp_path:
        cfg = deep_merge(cfg, json.load(open(exp_path)))
    cfg = deep_merge(cfg, parse_overrides(cli_items))
    bad = unknown_keys(cfg, DEFAULTS)
    if bad:
        raise KeyError(f"未知配置项（拼写错误？）: {bad}")
    text = json.dumps(cfg, sort_keys=True, ensure_ascii=False, indent=2)
    return cfg, text, hashlib.sha256(text.encode()).hexdigest()[:8]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        exp = os.path.join(d, "slow_approach.json")
        json.dump({"grasp": {"max_speed": 0.03, "approach_cm": 12}}, open(exp, "w"))
        cfg, text, h = resolve(exp, ["seed=7"])
        print("合成后的配置（哈希", h + "）：")
        print(text)
        cfg2, _, h2 = resolve(exp, ["seed=7"])
        print("同样的输入，哈希相同：", h == h2)
        _, _, h3 = resolve(exp, ["seed=8"])
        print("只改种子，哈希不同：", h != h3, f"({h} → {h3})")
        try:
            resolve(exp, ["grasp.max_sped=0.03"])
        except KeyError as e:
            print("拼写错误被拦下：", e)
