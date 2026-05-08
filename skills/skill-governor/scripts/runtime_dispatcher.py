#!/usr/bin/env python3
import argparse
import json

from meta_gate import classify
from route_task import route


def dispatch(task_text: str, have_user_answers: bool = False, have_artifact_summary: bool = False, have_snip_batch: bool = False, snip_applied: bool = False):
    gate = classify(task_text)
    routed = route(task_text)

    if gate.get('structured_questioning_required') and not have_user_answers:
        return {
            'action': 'ask_user',
            'tool': 'feishu_ask_user_question',
            'reason': 'structured questioning required before execution',
            'questions': [
                {
                    'header': q.get('header', '问题')[:12],
                    'question': q.get('question', ''),
                    'multiSelect': False,
                    'options': []
                }
                for q in gate.get('structured_question_pack', [])
            ]
        }

    if routed.get('verifier_mode') == 'separated_verifier' and have_artifact_summary and not have_snip_batch:
        return {
            'action': 'spawn_verifier',
            'tool': 'sessions_spawn',
            'reason': 'executor output should be checked by separated verifier',
            'verifier_mode': 'separated_verifier'
        }

    if routed.get('snip_strategy') == 'mark_after_checkpoint' and have_snip_batch and not snip_applied:
        return {
            'action': 'apply_snip',
            'tool': 'exec',
            'reason': 'safe snip batch available after verified delivery',
            'snip_strategy': 'mark_after_checkpoint'
        }

    if have_user_answers and have_artifact_summary and (snip_applied or not have_snip_batch):
        return {
            'action': 'closeout',
            'tool': 'record_execution',
            'reason': 'questioning, verifier path, and snip phase are all satisfied',
            'closeout_state': 'runtime_closeout_ready'
        }

    return {
        'action': 'continue_execution',
        'tool': 'exec',
        'reason': 'no gating action pending'
    }


def main():
    ap = argparse.ArgumentParser(description='Governor runtime dispatcher for Claude Design phase3.')
    ap.add_argument('--task', required=True)
    ap.add_argument('--have-user-answers', action='store_true')
    ap.add_argument('--have-artifact-summary', action='store_true')
    ap.add_argument('--have-snip-batch', action='store_true')
    ap.add_argument('--snip-applied', action='store_true')
    args = ap.parse_args()
    print(json.dumps(dispatch(args.task, args.have_user_answers, args.have_artifact_summary, args.have_snip_batch, args.snip_applied), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
