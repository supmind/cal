import ti_system
import struct_db
import math

# --- Calculation Modules ---
def calc_mu():
    """
    计算单筋/双筋/T形截面正截面极限抗弯承载力(Mu)。
    使用 `ti_system.dialog` 获取输入，调用 `struct_db` 获取材料属性，
    并显示格式化的结果。
    """
    title = "受弯正截面承载力(Mu)"
    c_options = ["C20","C25","C30","C35","C40","C45","C50"]
    r_options = ["HPB300","HRB335","HRB400","HRB500"]

    inputs = [
        "混凝土等级:" + str(c_options),
        "钢筋等级:" + str(r_options),
        "宽度b(mm):",
        "高度h(mm):",
        "as(mm):",
        "受拉钢筋As(mm²):",
        "受压钢筋As'(mm²):0", # Default to 0
        "翼缘宽bf'(mm):0",   # Default to 0
        "翼缘高hf'(mm):0"    # Default to 0
    ]

    values = ti_system.dialog(title, inputs, "计算")
    if not values:
        return "concrete" # User cancelled

    try:
        c_grade = values[0]
        r_grade = values[1]
        b = float(values[2])
        h = float(values[3])
        a_s = float(values[4])
        As = float(values[5])
        As_p = float(values[6])
        bf_p = float(values[7])
        hf_p = float(values[8])
    except (ValueError, TypeError):
        ti_system.dialog("错误", "输入无效。请输入数字。", "确定")
        return "concrete"

    c_props = struct_db.get_concrete_props(c_grade)
    r_props = struct_db.get_rebar_props(r_grade)

    if not c_props or not r_props:
        ti_system.dialog("错误", "未能获取材料属性。", "确定")
        return "concrete"

    fc = c_props["fc"]
    alpha1 = c_props["alpha1"]
    xib = c_props["xib"]
    fy = r_props["fy"]

    if bf_p == 0: bf_p = b
    is_t_section = True if (bf_p > b and hf_p > 0) else False

    h0 = h - a_s
    x = 0

    # Core logic from GB 50010-2010
    # Assuming fy' = fy
    if is_t_section:
        x_t_check = (fy * As - fy * As_p) / (alpha1 * fc * bf_p)
        if x_t_check <= hf_p:
            x = x_t_check
        else:
            x = (fy * As - fy * As_p - alpha1 * fc * (bf_p - b) * hf_p) / (alpha1 * fc * b)
    else:
        x = (fy * As - fy * As_p) / (alpha1 * fc * b)

    xi = x / h0
    is_over_reinforced = True if xi > xib else False

    mu_val = 0
    if not is_over_reinforced:
        if is_t_section and x > hf_p:
            mu_val = alpha1 * fc * b * x * (h0 - 0.5 * x) + alpha1 * fc * (bf_p - b) * hf_p * (h0 - 0.5 * hf_p) + fy * As_p * (h0 - a_s)
        else: # Rectangular or T-beam Case 1
            mu_val = alpha1 * fc * bf_p * x * (h0 - 0.5 * x) + fy * As_p * (h0 - a_s)

    # --- Format Output ---
    summary_str = "--- 输入参数摘要 ---\n"
    summary_str += f"混凝土: {c_grade}, 钢筋: {r_grade}\n"
    summary_str += f"b={b}, h={h}, as={a_s}\n"
    summary_str += f"As={As}, As'={As_p}\n"
    if is_t_section:
        summary_str += f"bf'={bf_p}, hf'={hf_p}\n"

    calc_str = "\n--- 计算过程 ---\n"
    calc_str += f"fc={fc}, fy={fy}, α1={alpha1}, ξb={xib}\n"
    calc_str += f"有效高度 h0 = {h0:.1f} mm\n"
    calc_str += f"受压区高度 x = {x:.2f} mm\n"
    calc_str += f"相对受压区高度 ξ = {xi:.3f}\n"

    result_str = "\n--- 最终结果 ---\n"
    if is_over_reinforced:
        result_str += f"警告: 超筋破坏! (ξ > ξb)\n"
        result_str += f"ξ = {xi:.3f} > {xib}\n"
        result_str += "按规范不允许。Mu不适用。"
    else:
        result_str += f"适筋/少筋破坏 (ξ <= ξb)\n"
        result_str += f"极限弯矩 Mu = {mu_val/1e6:.2f} kNm"

    ti_system.dialog(title, summary_str + calc_str + result_str, "确定")
    return "concrete"

def calc_vu():
    """
    验算矩形截面梁的斜截面抗剪承载力 (Vu)。
    """
    title = "斜截面抗剪承载力(Vu)"
    c_options = ["C20","C25","C30","C35","C40","C45","C50"]
    r_options = ["HPB300","HRB335","HRB400"]

    inputs = [
        "混凝土等级:" + str(c_options),
        "箍筋等级:" + str(r_options),
        "剪力设计值V(kN):",
        "宽度b(mm):",
        "有效高h0(mm):",
        "箍筋肢数n:",
        "箍筋直径d(mm):",
        "箍筋间距s(mm):"
    ]

    values = ti_system.dialog(title, inputs, "计算")
    if not values:
        return "concrete"

    try:
        c_grade = values[0]
        r_grade = values[1]
        Vd = float(values[2])
        b = float(values[3])
        h0 = float(values[4])
        n_legs = int(values[5])
        d_s = float(values[6])
        s = float(values[7])
    except (ValueError, TypeError):
        ti_system.dialog("错误", "输入无效。请输入数字。", "确定")
        return "concrete"

    c_props = struct_db.get_concrete_props(c_grade)
    r_props = struct_db.get_rebar_props(r_grade)

    if not c_props or not r_props:
        ti_system.dialog("错误", "未能获取材料属性。", "确定")
        return "concrete"

    fc = c_props["fc"]
    ft = c_props["ft"]
    fyv = r_props["fyv"]

    # --- Core Logic & Formulas (GB 50010-2010 Sec 6.3) ---
    # 1. Section capacity check
    V_max_kN = (0.25 * 1.0 * fc * b * h0) / 1000  # βc=1.0

    # 2. Provided stirrup capacity
    Asv1 = math.pi * (d_s / 2)**2
    V_cs_kN = (0.7 * ft * b * h0 + fyv * (n_legs * Asv1 / s) * h0) / 1000

    # 3. Minimum stirrup ratio check
    rho_sv_min = 0.24 * ft / fyv
    rho_sv_actual = (n_legs * Asv1) / (b * s)

    # --- Format Output ---
    summary_str = "--- 输入参数摘要 ---\n"
    summary_str += f"混凝土: {c_grade}, 箍筋: {r_grade}, V={Vd}kN\n"
    summary_str += f"b={b}, h0={h0}, n={n_legs}, d={d_s}, s={s}\n"

    result_str = "\n--- 验算结果 ---\n"

    # Check 1
    result_str += f"1. 截面尺寸验算 (V ≤ 0.25*fc*b*h0):\n"
    result_str += f"   V_max = {V_max_kN:.2f} kN. "
    result_str += "结论: 满足!\n" if Vd <= V_max_kN else "结论: 不满足!\n"

    # Check 2
    result_str += f"2. 箍筋配置验算 (Vd ≤ Vcs):\n"
    result_str += f"   截面抗剪承载力 Vcs = {V_cs_kN:.2f} kN. "
    result_str += "结论: 满足!\n" if Vd <= V_cs_kN else "结论: 不满足!\n"

    # Check 3
    result_str += f"3. 最小配箍率验算 (ρ_sv ≥ ρ_sv_min):\n"
    result_str += f"   实际配箍率 ρ_sv = {rho_sv_actual:.5f}.\n"
    result_str += f"   最小配箍率 ρ_sv_min = {rho_sv_min:.5f}. "
    result_str += "结论: 满足!" if rho_sv_actual >= rho_sv_min else "结论: 不满足!"

    ti_system.dialog(title, summary_str + result_str, "确定")
    return "concrete"

# --- Menu Functions ---
def main_menu():
    """Displays the main menu and returns the next menu state."""
    title = "结构工程师专用计算器 v1.0 (Python)"
    options = ["1. 混凝土结构", "2. 钢结构", "3. 退出"]

    # The dialog function returns the 1-based index of the choice
    choice_index = ti_system.dialog(title, str(options), "选择")

    if choice_index == 1:
        return "concrete"
    elif choice_index == 2:
        ti_system.dialog("Info", "钢结构模块正在开发中。", "确定")
        return "main" # Stay in the main menu
    elif choice_index == 3:
        return "exit"
    return "main" # Default return

def concrete_menu():
    """Displays the concrete menu and returns the next menu state or calls a calc module."""
    title = "混凝土结构"
    options = ["1. 受弯正截面承载力(Mu)", "2. 斜截面抗剪承载力(Vu)", "3. 返回主菜单"]

    choice_index = ti_system.dialog(title, str(options), "选择")

    if choice_index == 1:
        return calc_mu()
    elif choice_index == 2:
        return calc_vu()
    elif choice_index == 3:
        return "main"
    return "concrete" # Default return

# --- Main Program Loop ---
def main():
    current_menu = "main"
    while current_menu != "exit":
        if current_menu == "main":
            current_menu = main_menu()
        elif current_menu == "concrete":
            current_menu = concrete_menu()

    ti_system.dialog("Status", "程序已退出。", "完成")

# Run the main program
main()