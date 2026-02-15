# orchestrator.py
class EvaluationOrchestrator:
    def __init__(self, api_handler):
        self.api = api_handler
        self.evaluators = [
            ParticipantProtectionEvaluator(api_handler),
            ConsentProcessEvaluator(api_handler),
            RiskBenefitEvaluator(api_handler),
            ConfidentialityEvaluator(api_handler),
            RecruitmentEvaluator(api_handler)
        ]

    async def evaluate_application(self, document: str) -> dict:
        """Main evaluation pipeline"""

        # 1. Run all evaluators (can be parallel or sequential)
        results = await self._run_evaluators(document)

        # 2. Aggregate results across all evaluators
        final_checklist = self._compile_checklist(results)

        # 3. Detect conflicts (e.g., two evaluators disagree)
        conflicts = self._detect_conflicts(results)

        # 4. Generate overall recommendation
        recommendation = self._make_recommendation(final_checklist, conflicts)

        # 5. Create final report
        return self._generate_report(final_checklist, results, recommendation)