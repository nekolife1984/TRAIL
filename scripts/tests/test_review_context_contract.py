import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ReviewContextContractTests(unittest.TestCase):
    def test_context_and_rejection_are_part_of_review_rules(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '想定ユーザー', '動作環境', 'データの性質', '個人・ローカル限定',
            '不特定多数・外部アクセスあり', '原則として必須にしない',
            '責任者の最終判断', '文脈が変わった場合', '再評価',
            '単に対応コストが高いだけでは拒否しない', '推測で安全と決めつけない',
            '過剰と判断した理由／判断者・合意／状態：採用せず',
            '前提条件の現実味', '意図的に作らないと起きないか', '強い権限や特殊な状態',
            '影響の可逆性', '履歴・バックアップ・再生成', '不可逆な影響は厳格に見る',
            '既存の緩和策', '他の層で既に止まっているか', '単体の弱さだけで実害と判断しない',
            '個人情報・認証情報・金銭に関するデータや法規制が絡む事項',
            'データの性質を必ず明示する', '個人・ローカル限定でも水準を下げない',
            '試作から本番への移行も文脈の変更として扱う',
            'この下限は、以下の緩和の目安より優先する',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        self.assertEqual(text.count('- 利用文脈：想定ユーザー'), 2)

    def test_required_findings_consider_context_and_impact(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '必須かどうかは、利用文脈に照らして総合的に判断する',
            '通常利用で起こるか、どの契約が破られるか、実際の影響、代替経路の有無、回復可能性を考慮する',
            '表示不具合にも同じ基準を適用し、一律に提案としない',
            '必要な項目が表示されず、利用者が確認済みと誤認して先に進むおそれがある場合は必須になり得る',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_initial_review_includes_invariants_and_combination_table(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '初回レビューの依頼には、受け入れ条件・差分・利用文脈に加えて次の2点を添える',
            '今回守る不変条件：変更後も成立すべき条件',
            '組み合わせ表：入力や状態の組み合わせと期待結果',
            '小さな変更で該当しない項目は、その旨を明示すれば省略できる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_re_review_covers_the_full_diff_and_three_priorities(self):
        text = (ROOT / '.agents/skills/trail-workflow/docs/07-review.md').read_text(encoding='utf-8')
        for phrase in (
            '指摘対応で差分が変わった場合は、過去のレビュー結果を流用せず、変更後の最終差分全体を再レビューする',
            '次の3点を重点的に確認する',
            '前回の指摘が解消されたか',
            '修正が共通処理の利用箇所にどう影響するか',
            '合意した不変条件が維持されているか',
            '重点外でも、正しさ・安全性を損なう問題を見つけたら指摘できる',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_workflow_transmits_context_and_tracks_rejection(self):
        text = (ROOT / '.agents/skills/trail-workflow/SKILL.md').read_text(encoding='utf-8')
        for phrase in (
            '想定ユーザー・動作環境', '結果と利用文脈', '過剰な必須指摘の不採用', '文脈変更時に再評価',
            '個人情報等を扱う変更でのデータの性質の明示は[レビュールール](docs/07-review.md#利用文脈)に従い必須',
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
