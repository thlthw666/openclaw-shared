#!/usr/bin/env python3
import argparse
import json
import sys

from meta_gate import classify


def compile_questions(task_text: str):
    gate = classify(task_text)
    pack = gate.get('structured_question_pack') or []
    questions = []
    for item in pack:
        header = item.get('header', '问题')[:12]
        questions.append({
            'header': header,
            'question': item.get('question', ''),
            'multiSelect': False,
            'options': []
        })
    return {
        'task_text': task_text,
        'structured_questioning_required': gate.get('structured_questioning_required', False),
        'questioning_policy': gate.get('questioning_policy'),
        'questions': questions,
        'note': 'Use this payload with feishu_ask_user_question when structured questioning is required.'
    }


def main():
    ap = argparse.ArgumentParser(description='Compile Governor structured question pack into Feishu ask-user payload.')
    ap.add_argument('--task', required=True)
    args = ap.parse_args()
    print(json.dumps(compile_questions(args.task), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
