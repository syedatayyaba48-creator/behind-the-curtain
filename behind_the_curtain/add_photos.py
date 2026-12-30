"""Put this in the behind_the_curtain folder and run:  python add_photos.py"""
import glob, json, shutil

NAMES = {
    1: {3:"refusal_letter",4:"key_log",5:"broker_letter",6:"alarm_log",7:"fuse_note",8:"taxi_booking",10:"tasting_sheet",
        12:"steward_account",13:"rose_voss_record",14:"study_shortcut_map",15:"clock_door"},
    2: dict(enumerate("understudy_note bookmaker_letter pawn_ledger safe_log dresser_account cue_log pip_account insurance_policy "
                      "prop_sheet sewing_log pawnshop_family traproom_map crew_account".split(), 3)),
    3: dict(enumerate("collector_letter warning_letter valuation_notes key_receipt loan_log cloakroom_ticket nephew_confession "
                      "set_list plant_door_log terrace_log apprentice_record corridor_map kitchen_sheet".split(), 3)),
}

for path in glob.glob("cases/case_*.json"):
    with open(path, encoding="utf-8") as f:
        case = json.load(f)
    shutil.copy(path, path + ".bak")
    count = 0
    for clue in case["evidence"]:
        name = NAMES.get(case["number"], {}).get(int(clue["id"][1:]))
        if name:
            clue["photo"] = f"evidence/{name}.png"
            count += 1
    with open(path, "w", encoding="utf-8") as f:
        json.dump(case, f, indent=2, ensure_ascii=False)
    print(path, "-", count, "pictures linked")
