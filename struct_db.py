# struct_db.py

def get_concrete_props(c_grade_str):
    """
    根据混凝土等级字符串，返回一个包含其设计值的字典。
    依据: GB 50010-2010 表 4.1.3-1 和 表 6.2.6

    Args:
        c_grade_str (str): 混凝土等级, e.g., "C30".

    Returns:
        dict: 包含 {fc, ft, alpha1, xib} 的字典，如果未找到则返回 None。
    """
    props = {
        "C20": {"fc": 9.6, "ft": 1.1, "alpha1": 1.0, "xib": 0.518},
        "C25": {"fc": 11.9, "ft": 1.27, "alpha1": 1.0, "xib": 0.518},
        "C30": {"fc": 14.3, "ft": 1.43, "alpha1": 1.0, "xib": 0.518},
        "C35": {"fc": 16.7, "ft": 1.57, "alpha1": 1.0, "xib": 0.518},
        "C40": {"fc": 19.1, "ft": 1.71, "alpha1": 1.0, "xib": 0.518},
        "C45": {"fc": 21.1, "ft": 1.8, "alpha1": 1.0, "xib": 0.518},
        "C50": {"fc": 23.1, "ft": 1.89, "alpha1": 1.0, "xib": 0.518},
        "C55": {"fc": 25.3, "ft": 1.96, "alpha1": 0.99, "xib": 0.459},
        "C60": {"fc": 27.5, "ft": 2.04, "alpha1": 0.99, "xib": 0.459}
    }
    return props.get(c_grade_str, None)

def get_rebar_props(r_grade_str):
    """
    根据钢筋等级字符串，返回一个包含其设计值的字典。
    依据: GB 50010-2010 表 4.2.3-1

    Args:
        r_grade_str (str): 钢筋等级, e.g., "HRB400".

    Returns:
        dict: 包含 {fy, fyv} 的字典，如果未找到则返回 None。
    """
    props = {
        "HPB300": {"fy": 270, "fyv": 270},
        "HRB335": {"fy": 300, "fyv": 300},
        "HRB400": {"fy": 360, "fyv": 360},
        "HRB500": {"fy": 435, "fyv": 435}
    }
    return props.get(r_grade_str, None)