"""润色后的术语与缩写一致性检查（报警器，不是裁判）。
1) 缩写：首次出现前是否定义过，形如 "full name (ABC)"；定义后是否又被重复定义；
2) 术语表：同一概念是否混用了多个写法（术语表里每行 "标准写法 | 变体1 | 变体2"）。
用法: python examples/check_terms.py paper.txt glossary.txt
无参数时运行内置示例。
"""
import re, sys

def check(text, glossary_lines):
    msgs = []
    defined = {}
    for m in re.finditer(r"\(([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*)\)", text):
        ab = m.group(1)
        if ab in defined:
            msgs.append(f"重复定义缩写 {ab}（第 {text[:m.start()].count(chr(10))+1} 行）")
        else:
            defined[ab] = m.start()
    for m in re.finditer(r"\b([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*)\b", text):
        ab = m.group(1)
        if ab in defined and m.start() < defined[ab] - 1:
            msgs.append(f"缩写 {ab} 在定义之前就出现了（第 {text[:m.start()].count(chr(10))+1} 行）")
            defined[ab] = -1  # 只报一次
    never = sorted({m.group(1) for m in re.finditer(r"\b([A-Z][A-Za-z0-9]*[A-Z][A-Za-z0-9]*)\b", text)} - set(defined))
    if never:
        msgs.append(f"从未定义的缩写（公认的如 RGB 可忽略）：{never}")
    for line in glossary_lines:
        forms = [f.strip() for f in line.split("|") if f.strip()]
        if len(forms) < 2: continue
        used = {f: len(re.findall(re.escape(f), text, re.I)) for f in forms}
        if sum(1 for v in used.values() if v) > 1:
            msgs.append(f"术语混用：{used}（标准写法：{forms[0]}）")
    return msgs

DEMO = """We mount a D405 camera on the wrist and estimate the grasp pose with an RGB-D network to maximize GSR.
The quadruped stands while the arm executes the grasping configuration.
Hand-eye calibration (HEC) is performed once per session; the HEC residual is logged.
We report the grasp success rate (GSR). A trial counts as a success if the object is held for 3 s.
Compared with the open-loop baseline, our closed-loop grasp pose correction improves GSR.
Model predictive control (MPC) is used for the arm. Later, model predictive control (MPC) is tuned.
The robot uses MPC and a whole-body controller (WBC); see WBC details in Sec. 4.
"""
DEMO_GLOSS = ["grasp pose | grasping configuration | grasp configuration",
              "grasp success rate | success ratio"]

if __name__ == "__main__":
    if len(sys.argv) == 3:
        text = open(sys.argv[1], encoding="utf-8").read()
        gl = open(sys.argv[2], encoding="utf-8").read().splitlines()
    else:
        text, gl = DEMO, DEMO_GLOSS
    out = check(text, gl)
    print("\n".join(out) if out else "未发现问题（不代表没有问题）")
