#!/usr/bin/env python3
import argparse
import json


def classify(text: str):
    t = (text or '').lower()
    if 'doc_url missing' in t or '文档链接缺失' in t:
        return 'doc_link_missing'
    if 'last mile' in t or '尾收口失败' in t or '发送失败' in t:
        return 'last_mile_delivery_failure'
    if 'premature completion' in t or '提前宣称完成' in t:
        return 'premature_completion'
    return 'unknown_delivery_tail_fault'


def main():
    ap = argparse.ArgumentParser(description='Classify delivery tail faults for Governor.')
    ap.add_argument('--input', default='')
    args = ap.parse_args()
    samples = [args.input] if args.input else [
        'doc_url missing',
        'last mile delivery failure',
        'premature completion',
    ]
    out = [{'sample': s, 'fault_class': classify(s)} for s in samples]
    print(json.dumps({'count': len(out), 'results': out}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
