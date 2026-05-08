#!/usr/bin/env python3
import argparse
import json
import hashlib

from meta_gate import classify
from route_task import route


def stable_hash(text: str) -> str:
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:16]


def build_verifier_task(task_text: str, artifact_summary: str):
    gate = classify(task_text)
    route_result = route(task_text)
    input_hash = stable_hash(task_text)
    verifier_prompt = {
        'goal': '独立验收主执行结果，不复用主执行的自我判断。',
        'success_criteria': [
            '核对输出是否满足原始 goal',
            '核对 evidence/链接/文件是否真实存在',
            '核对是否满足 execution / verifier / delivery 三层验收口径'
        ],
        'failure_conditions': [
            '把主执行口头宣称当作验收通过',
            '未检查证据就通过',
            '发现问题但未返回 follow-up 风险'
        ],
        'source_task': task_text,
        'input_hash': input_hash,
        'artifact_summary': artifact_summary,
        'candidate_skills': route_result.get('candidate_skills', []),
        'acceptance_levels': route_result.get('acceptance_levels', ['execution', 'verifier', 'delivery']),
        'verifier_mode': 'separated_verifier',
        'questioning_policy': gate.get('questioning_policy'),
        'deliverable': 'Return Status / Result / Evidence / Risks / Next in verifier voice.'
    }
    return verifier_prompt


def main():
    ap = argparse.ArgumentParser(description='Build separated verifier task packet.')
    ap.add_argument('--task', required=True)
    ap.add_argument('--artifact-summary', default='')
    args = ap.parse_args()
    print(json.dumps(build_verifier_task(args.task, args.artifact_summary), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
