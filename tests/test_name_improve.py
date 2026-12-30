import pytest

from generators.util.name_improve import INPUT_CORRECTIONS, definition_improve, name_improve

# one case per rendering rule; the id names what the case proves.
# bare correction keys are not listed here, they are covered wholesale below.
CASES = [
    ("ifc-prefix-then-camel-split", "IfcActionRequest", "Action Request"),
    ("wordninja-splits-allcaps", "APPROACHSIGNAL", "Approach Signal"),
    ("aggregation-suffix", "Locations_LU[1:?]_L[1:2]", "Locations"),
    ("acronym-after-camel-split", "GlobalId", "Global ID"),
    ("acronym-trailing", "IfcGeographicCRS", "Geographic CRS"),
    ("digits-separated", "IC60269", "IC 60269"),
    ("trailing-plural-merged", "HEATEXCHANGERS", "Heat Exchangers"),
    ("longest-correction-wins", "IfcElectricApplianceDISHWASHER", "Electric Appliance Dishwasher"),
    ("pset-prefix-dropped", "Pset_WallCommon", "Wall Common"),
    ("prefix-rule-not-over-applied", "Relaxations", "Relaxations"),
    ("predefined-type-concatenation", "IfcWallSOLIDWALL", "Wall Solid Wall"),
    ("correction-inside-compound-below", "IfcFacilityPartCommonBELOWGROUND", "Facility Part Common Below-Ground"),
    ("correction-inside-compound-above", "IfcFacilityPartCommonABOVEGROUND", "Facility Part Common Above-Ground"),
    ("underscores-and-lowercase-connector", "WELDED_AND_INSERTABLE", "Welded and Insertable"),
    ("review-commericalissues", "COMMERICALISSUES", "Commercial Issues"),
    ("review-overturingplant", "OVERTURINGPLANT", "Overturning Plant"),
    ("review-spaceconfortcontroller", "SPACECONFORTCONTROLLER", "Space Comfort Controller"),
    ("review-constructedonsite", "CONSTRUCTEDONSITE", "Constructed On-Site"),
    ("review-sunblindactuator", "SUNBLINDACTUATOR", "Sunblind Actuator"),
    ("review-realtimebasedscheduler", "REALTIMEBASEDSCHEDULER", "Real-Time Based Scheduler"),
    ("review-realtimekeeper", "REALTIMEKEEPER", "Real-Time Keeper"),
    ("review-subgradebed", "SUBGRADEBED", "Subgrade Bed"),
    ("review-voltmeter_rms", "VOLTMETER_RMS", "Voltmeter RMS"),
    ("review-ppm", "PPM", "PPM"),
    ("review-h2o", "H2O", "H2O"),
    ("review-numberofmultimodefibers", "NumberOfMultiModeFibers", "Number of Multimode Fibers"),
    ("review-monoblocksleeper", "MONOBLOCKSLEEPER", "Monoblock Sleeper"),
    ("review-twoblocksleeper", "TWOBLOCKSLEEPER", "Two-Block Sleeper"),
    ("review-notinsulatedsleeper", "NOTINSULATEDSLEEPER", "Not-Insulated Sleeper"),
    ("review-2wayvalve", "2WAYVALVE", "2-Way Valve"),
    ("review-3wayvalve", "3WAYVALVE", "3-Way Valve"),
    ("review-laserscan_airborne", "LASERSCAN_AIRBORNE", "Laser Scan Airborne"),
]


@pytest.mark.parametrize("src, want", [(src, want) for _, src, want in CASES],
                         ids=[name for name, _, _ in CASES])
def test_name_improve(src, want):
    assert name_improve(src) == want


def test_every_input_correction_renders_to_its_own_value():
    wrong = {src: name_improve(src) for src, want in INPUT_CORRECTIONS.items() if name_improve(src) != want}
    assert not wrong


def test_definition_improve_flattens_linebreaks():
    assert definition_improve("A wall.\n\nMore text.") == "A wall.; More text."
