from week7_service import predict_ai_service_v2


def display_response(response):

    prediction = response["prediction"]

    guidance = response["policy_guidance"]

    print("\nTicketWise:")

    print(response["message"])

    if guidance is not None:

        print(
            "\nPolicy response status:",
            guidance["status"]
        )

        if guidance["sources"]:

            print("\nSources:")

            for source in guidance["sources"]:

                pages = ", ".join(
                    str(page)
                    for page in source["pages"]
                )

                print(
                    f"- {source['source']} "
                    f"(Page: {pages}, "
                    f"Record: {source['record_id']})"
                )

                print(f"  {source['url']}")

        print(
            "\nNote: Guidance is based on reviewed "
            "CloudJoi document snapshots."
        )

    elif prediction["status"] == "ok":

        print(
            "\nNote: This is a simulated routing "
            "prototype. No account lookup or "
            "transaction has been performed."
        )


def main():

    print("=" * 50)
    print("TICKETWISE — AI TICKET SUPPORT ASSISTANT")
    print("=" * 50)

    print(
        "\nLocal academic prototype."
        "\nDo not enter real personal or payment information."
        "\nType 'exit' to end the session."
    )

    while True:

        try:

            question = input("\nYou: ")

            if question.strip().casefold() in {
                "exit",
                "quit"
            }:

                print("\nThank you for using TicketWise!")
                break

            response = predict_ai_service_v2(question)

            display_response(response)

        except (KeyboardInterrupt, EOFError):

            print("\nSession ended.")
            break


if __name__ == "__main__":

    main()