from examples.neurosymbolic_recommendation import main


def test_recommendation_demo_top_choice():
    ranking = main()
    assert ranking[0][0] == "mirrorless_camera"
    assert ranking[0][1] > 1.0
