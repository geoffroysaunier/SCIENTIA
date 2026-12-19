from scientia.chat.excerpt import format_excerpt


def test_marks_both_ends_of_a_fragment_cut_mid_sentence():
    assert format_excerpt("modified quantum equality becomes") == (
        "… modified quantum equality becomes …"
    )


def test_keeps_a_complete_sentence_unchanged():
    assert format_excerpt("La chaleur est un transfert d'énergie.") == (
        "La chaleur est un transfert d'énergie."
    )


def test_marks_only_the_end_when_the_start_is_a_sentence_start():
    assert format_excerpt("Using Jensen's inequality we obtain") == (
        "Using Jensen's inequality we obtain …"
    )


def test_does_not_mark_the_start_of_an_equation():
    assert format_excerpt("⟨exp(−βW)⟩ = exp(−β∆F).") == "⟨exp(−βW)⟩ = exp(−β∆F)."


def test_strips_surrounding_whitespace_and_handles_empty_text():
    assert format_excerpt("  Fin de phrase.\n") == "Fin de phrase."
    assert format_excerpt("   ") == ""
