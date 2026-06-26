import re
import os
from typing import List, Dict

class CPPGuidelineScanner:
    """Basic scanner for common C++ Core Guideline violations."""
    
    RULES = {
        r"\bnew\b": ("R.11", "Avoid calling new and delete explicitly. Use make_unique or make_shared."),
        r"\bdelete\b": ("R.11", "Avoid calling new and delete explicitly. Use smart pointers."),
        r"\[\d+\]": ("Bounds.1", "Avoid using raw arrays. Use std::array or gsl::span instead."),
        r"\breinterpret_cast\b": ("Type.1", "Avoid reinterpret_cast. It breaks type safety."),
        r"\b(char|int|float)\s+\*": ("I.11", "Never transfer ownership by a raw pointer. Use smart pointers or GSL owner<T*> if necessary."),
        r"void\*": ("Type.2", "Avoid void*. Use templates or variants instead.")
    }

    @classmethod
    def scan_file(cls, file_path: str) -> List[Dict]:
        violations = []
        if not os.path.exists(file_path):
            return violations

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    for pattern, (rule_id, message) in cls.RULES.items():
                        if re.search(pattern, line):
                            violations.append({
                                "line": line_num,
                                "content": line.strip(),
                                "rule": rule_id,
                                "message": message
                            })
        except Exception as e:
            violations.append({"error": str(e)})
            
        return violations

def check_guidelines(path: str):
    """Entry point for checking C++ files in a path."""
    results = {}
    if os.path.isfile(path):
        results[path] = CPPGuidelineScanner.scan_file(path)
    elif os.path.isdir(path):
        for root, _, files in os.walk(path):
            for file in files:
                if file.endswith(('.cpp', '.h', '.hpp', '.cxx', '.cc')):
                    full_path = os.path.join(root, file)
                    violations = CPPGuidelineScanner.scan_file(full_path)
                    if violations:
                        results[full_path] = violations
    return results

if __name__ == "__main__":
    import sys
    import json
    if len(sys.argv) > 1:
        print(json.dumps(check_guidelines(sys.argv[1]), indent=2))
    else:
        print("Usage: python cpp_guidelines.py <path_to_cpp_files>")
