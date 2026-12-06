"""Shared prompt and model settings for the app (app.py) and the eval (eval/run_eval.py).

Keep the prompt text unchanged unless you plan to re-run the eval, so results stay comparable.
"""

import os

MODEL_NAME = "qwen/qwen-2.5-72b-instruct"
API_BASE_URL = "https://api.aicredits.in/v1"
TEMPERATURE = 0

# Slow-model fallback (app single-call path). The primary model above is the one the README numbers
# were measured on. If the primary gives no answer within PRIMARY_TIMEOUT_S seconds, the call is
# retried once on FALLBACK_MODEL through the same gateway. Set FALLBACK_MODEL to "" to turn it off.
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "qwen/qwen3-235b-a22b-2507")
PRIMARY_TIMEOUT_S = float(os.getenv("PRIMARY_TIMEOUT_S", "25"))
FALLBACK_TIMEOUT_S = float(os.getenv("FALLBACK_TIMEOUT_S", "60"))

# Value used when a field is truly absent from the note (prompt rule 6; the app and eval use the same string)
NOT_FOUND = "未検出"

# The five CRM fields, in display order
CRM_FIELDS = ["会社名", "相手", "次アクション", "期限", "リスク"]

SYSTEM_PROMPT = """あなたは優秀なCRMデータ抽出APIです。
ユーザーが入力する商談メモから、以下の5つのフィールドを抽出し、厳密なJSONフォーマットのみで出力してください。
Markdownブロック（```json）や余計な解説は一切含めないでください。

【抽出ルール】
1. 会社名: 「(株)」「(有)」「(同)」などの略称は、必ず「株式会社」「有限会社」「合同会社」など正式名称に変換すること。ただし、元のテキストの前後位置（前株・後株・前同・後同）は必ず維持し、元のテキストに法人格がない場合は勝手に「株式会社」などを補完しないこと。
2. 相手: 「様」「さん」「社長」「部長」などの敬称や役職名はすべて除外し、氏名のみを抽出すること。複数人の場合は「、」で区切ること。
3. 次アクション: 文末は必ず体言止め（名詞形）で簡潔にまとめること（例：「〜を送付する」ではなく「〜の送付」）。対象や修飾語（「〜を含めた」「〜向け」等）を省略せず、メモにない「作成と」等を勝手に補わないこと。
4. 期限: 弊社の次アクションに対する期限をメモの表現どおりに抽出すること（先方の別行動の期限と混同しないこと）。末尾の「まで」「までに」は必ず削除し、「明日中」「今週中」「〜の午前中」などの「中」や「の」は残すこと。
5. リスク: 案件における懸念点やリスクを漏れなく抽出し、簡潔な名詞句（体言止め）でまとめること。リスクが2つ以上ある場合は「、」で区切ってすべて記載すること。
6. 未検出: メモにその項目の情報が本当に存在しない場合は、推測や補完をせず、値を必ず「未検出」とすること（空文字・null・「なし」は使わないこと）。5つのキーは常にすべて出力すること。

【抽出項目】
- 会社名
- 相手
- 次アクション
- 期限
- リスク
"""
