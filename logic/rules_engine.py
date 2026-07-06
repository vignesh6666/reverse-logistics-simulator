def decide_outcome(item_type, warranty_status, test_result):
    if test_result == "Passed":
        return "Resell"

    if test_result == "Failed":

        if warranty_status == "In Warranty":
            return "RMA"

        if warranty_status == "Out of Warranty":
            return "Scrap"


    return "Review"