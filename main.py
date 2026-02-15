"""
Main script to test the IRB AI Agent evaluator system.
"""

import asyncio

from irb_ai_agent.evaluators.recruitment_evaluator import RecruitmentEvaluator
from irb_ai_agent.input_handler import InputHandler


async def main():
    """Run the IRB evaluation system."""

    # ============================================================
    # SECTION 1: Initial Setup and Evaluator Selection
    # ============================================================

    print("=" * 60)
    print("IRB AI AGENT - EVALUATOR SYSTEM")
    print("=" * 60)

    # Ask user which evaluator to run
    print("\nAvailable Evaluators:")
    print("  - Participant Protection (Criteria 1-6)")
    print("  - Consent Process (Criteria 9-14)")
    print("  - Risk Benefit (Criteria 7-8)")
    print("  - Recruitment (Criterion 15)")

    choice = input("\nEnter evaluator name: ").strip().lower()

    if choice == "participant protection" or choice == "participant":
        from irb_ai_agent.evaluators.participant_protection_evaluator import ParticipantProtectionEvaluator
        evaluator = ParticipantProtectionEvaluator()
    elif choice == "consent process" or choice == "consent":
        from irb_ai_agent.evaluators.consent_process_evaluator import ConsentProcessEvaluator
        evaluator = ConsentProcessEvaluator()
    elif choice == "risk benefit" or choice == "risk":
        from irb_ai_agent.evaluators.risk_benefit_evaluator import RiskBenefitEvaluator
        evaluator = RiskBenefitEvaluator()
    elif choice == "recruitment":
        from irb_ai_agent.evaluators.recruitment_evaluator import RecruitmentEvaluator
        evaluator = RecruitmentEvaluator()
    else:
        print("❌ Invalid choice. Exiting.")
        return

    # ============================================================
    # SECTION 2: Report Format Selection
    # ============================================================

    print("\nReport Format:")
    print("  1. Full Report (all criteria)")
    print("  2. Brief Report (only No/N/A criteria)")

    format_choice = input("\nEnter format choice (1 or 2): ").strip()

    # ============================================================
    # SECTION 3: Document Input
    # ============================================================

    handler = InputHandler()

    document = handler.interactive_document_input("Application 2025081300000757")

    if not document:
        print("❌ No document provided. Exiting.")
        return

    # ============================================================
    # SECTION 4: Run Evaluation
    # ============================================================

    print("\n📋 Initializing evaluator...")
    print("✓ Evaluator initialized")
    print("\n🔍 Analyzing IRB application...")
    print("=" * 60)

    # Run evaluation
    result = await evaluator.evaluate(document)

    print("\n✓ Evaluation complete!\n")

    # ============================================================
    # SECTION 5: Display Assessment Results
    # ============================================================

    if format_choice == "2":
        evaluator.formatter.print_brief_evaluation_results(result)
    else:
        evaluator.print_evaluation_results(result)

    print("\n" + "=" * 60)
    print("✓ Assessment complete!")

    # # ============================================================
    # # SECTION 5: Ask if User Wants to Check Assessment
    # # ============================================================
    #
    # print("=" * 60)
    # while True:
    #     check_response = input("Would you like to check the assessment? (y/n): ").strip().lower()
    #
    #     if check_response in ['yes', 'y']:

    # Display results based on chosen format
    # if format_choice == "2":
    #     evaluator.formatter.print_brief_evaluation_results(result)
    # else:
    #         evaluator.print_evaluation_results(result)
    #
    # print("\n" + "=" * 60)
    # print("✓ Assessment check complete!")
    # break
    #
    # elif check_response in ['no', 'n']:
    #     print("\n✓ Assessment completed. Results not displayed.")
    #     break
    #
    # else:
    #     print("❌ Invalid input. Please enter 'y' for yes or 'n' for no.")

    # ============================================================
    # SECTION 6: Ask if User Wants to Evaluate Another Application
    # ============================================================

    print("\n" + "=" * 60)
    while True:
        continue_response = input("Would you like to evaluate another application? (y/n): ").strip().lower()

        if continue_response in ['yes', 'y']:
            print("\n🔄 Starting new evaluation...\n")
            await main()
            break

        elif continue_response in ['no', 'n']:
            print("\n" + "=" * 60)
            print("✓ IRB AI Agent session complete. Thank you!")
            print("=" * 60)
            break

        else:
            print("❌ Invalid input. Please enter 'y' for yes or 'n' for no.")

    # Display results
    # if format_choice == "2":
    #     evaluator.formatter.print_brief_evaluation_results(result)
    # else:
    #     evaluator.print_evaluation_results(result)

if __name__ == "__main__":
    asyncio.run(main())