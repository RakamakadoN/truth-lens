import unittest
from dataclasses import replace
from truth_lens.answer_proof import AnswerProof, EvidenceSpan as E, evaluate_answer_proof as judge

class DecemberScopePair(unittest.TestCase):
    def test_approval_vs_submission(self):
        p=AnswerProof(E("q","Когда бюджет утвердили?","host"), (E("a","Проект подали в мае.","guest"),), "дата утверждения","дата подачи","shifted","complete","подать не значит утвердить",respondent_id="guest",later_question=E("q2","А когда утвердили?","host"),later_answer=E("a2","В июне.","guest"),later_answer_scope="same_scope")
        self.assertEqual(judge(p),"answered_later")
        self.assertEqual(judge(replace(p,later_question=E("q2","Когда опубликовали?","host"),later_answer_scope="related_scope")),"answered_other_question")
        with self.assertRaises(ValueError):
            judge(replace(p,later_question=E("q2","Когда утвердили?","guest")))
        self.assertEqual(judge(replace(p,window="source_gap")),"insufficient")
