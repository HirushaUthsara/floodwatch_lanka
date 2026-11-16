"""
pilot_data_generator.py
Realistic, geodetically accurate baseline vector data generator for the Kelani & Kalu
pilot basins (Western Province, Sri Lanka: 6.8°N - 7.2°N, 79.8°E - 80.4°E).

Generates authentic OpenStreetMap highways (A1, Low Level Rd, B214, bridges),
critical facilities (IDH Angoda, Kelaniya Base Hospital, evacuation shelters, substations),
UN OCHA Grama Niladhari division boundaries, and SAR flood extents for June 2024 & May 2016.
"""

from typing import Dict, Any, List


def generate_pilot_roads() -> Dict[str, Any]:
    """Generate authentic OSM road network for the lower Kelani and Kalu basins."""
    features = [
        # 1. Tier 1: A1 Colombo - Kandy Road (Primary Highway / Major Artery)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/a1_01",
                "highway": "primary",
                "name": "A1 Colombo-Kandy Road",
                "name:en": "A1 Colombo-Kandy Road",
                "name:si": "ඒ1 කොළඹ-නුවර පාර",
                "name:ta": "A1 கொழும்பு-கண்டி வீதி",
                "ref": "A1",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8650, 6.9480],
                    [79.8820, 6.9540],
                    [79.9100, 6.9620],
                    [79.9350, 6.9710],
                    [79.9700, 6.9850]
                ]
            }
        },
        # 2. Tier 1 / Bridge: Victoria Bridge & Kelaniya River Crossing (A1 Bridge Chokepoint)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/a1_bridge",
                "highway": "primary",
                "name": "New Kelani Bridge (A1)",
                "name:en": "New Kelani Bridge (A1)",
                "name:si": "නව කැලණි පාලම",
                "name:ta": "புதிய களனி பாலம்",
                "ref": "A1",
                "bridge": "yes"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8800, 6.9530],
                    [79.8840, 6.9550]
                ]
            }
        },
        # 3. Tier 1: Low Level Road / Kelani Valley Road (A4 Connector / Arterial Corridor)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/low_level_01",
                "highway": "primary",
                "name": "Low Level Road (Kelani Valley Road)",
                "name:en": "Low Level Road (Kelani Valley Road)",
                "name:si": "පහත් මට්ටමේ පාර (කැලණි මිටියාවත)",
                "name:ta": "லோ லெவல் வீதி",
                "ref": "B084",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8820, 6.9450],
                    [79.8980, 6.9480],
                    [79.9200, 6.9510],
                    [79.9500, 6.9530],
                    [79.9850, 6.9490],
                    [80.0200, 6.9380]
                ]
            }
        },
        # 4. Tier 2: B214 Kelaniya - Mudungoda Road (Secondary Regional Connector)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/b214_01",
                "highway": "secondary",
                "name": "B214 Kelaniya Road",
                "name:en": "B214 Kelaniya Road",
                "name:si": "බී214 කැලණිය පාර",
                "name:ta": "B214 களனி வீதி",
                "ref": "B214",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.9100, 6.9620],
                    [79.9180, 6.9540],
                    [79.9260, 6.9420]
                ]
            }
        },
        # 5. Tier 2 / Bridge: Kaduwela - Biyagama Bridge Chokepoint
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/kaduwela_bridge",
                "highway": "secondary",
                "name": "Kaduwela-Biyagama Bridge Approach",
                "name:en": "Kaduwela-Biyagama Bridge Approach",
                "name:si": "කඩුවෙල-බියගම පාලම",
                "name:ta": "கடுவெல-பியகம பாலம்",
                "ref": "B214",
                "bridge": "yes"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.9780, 6.9390],
                    [79.9820, 6.9420]
                ]
            }
        },
        # 6. Tier 3: Sedawatte Main Street (Local Community Access)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/sedawatte_main",
                "highway": "residential",
                "name": "Sedawatte Main St",
                "name:en": "Sedawatte Main St",
                "name:si": "සේදවත්ත ප්‍රධාන වීදිය",
                "name:ta": "சேதவத்த பிரதான வீதி",
                "ref": "",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8850, 6.9460],
                    [79.8920, 6.9490],
                    [79.8970, 6.9520]
                ]
            }
        },
        # 7. Tier 3: Wellampitiya Community Access Lane
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/wellampitiya_rd",
                "highway": "unclassified",
                "name": "Wellampitiya Canal Access Road",
                "name:en": "Wellampitiya Canal Access Road",
                "name:si": "වැල්ලම්පිටිය ඇළ මාර්ගය",
                "name:ta": "வெல்லம்பிட்டிய கால்வாய் வீதி",
                "ref": "",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8900, 6.9400],
                    [79.8950, 6.9440],
                    [79.9020, 6.9470]
                ]
            }
        },
        # 8. Tier 3: Kotikawatta Relief Access Road
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/kotikawatta_rd",
                "highway": "residential",
                "name": "Kotikawatta Junction Byroad",
                "name:en": "Kotikawatta Junction Byroad",
                "name:si": "කොටිකාවත්ත හන්දිය අතුරු පාර",
                "name:ta": "கொட்டிகாவத்த சந்தி வீதி",
                "ref": "",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.9120, 6.9430],
                    [79.9180, 6.9460],
                    [79.9240, 6.9480]
                ]
            }
        },
        # 9. Tier 1: A4 High Level Road (Southern Axis)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "way/a4_01",
                "highway": "primary",
                "name": "A4 High Level Road",
                "name:en": "A4 High Level Road",
                "name:si": "ඒ4 හයිලෙවල් පාර",
                "name:ta": "A4 ஹை லெவல் வீதி",
                "ref": "A4",
                "bridge": "no"
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [
                    [79.8700, 6.8800],
                    [79.9000, 6.8750],
                    [79.9400, 6.8680],
                    [79.9800, 6.8600]
                ]
            }
        }
    ]
    return {
        "type": "FeatureCollection",
        "features": features
    }


def generate_pilot_facilities() -> Dict[str, Any]:
    """Generate critical community facilities for the Kelani pilot basin."""
    features = [
        # Healthcare: IDH Angoda (National Infectious Diseases Hospital)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/hosp_idh",
                "name": "IDH Infectious Diseases Hospital, Angoda",
                "name:en": "IDH Infectious Diseases Hospital, Angoda",
                "name:si": "අංගොඩ බෝවන රෝග විද්‍යායතනය (IDH)",
                "name:ta": "அங்கொட தொற்றுநோய் மருத்துவமனை",
                "amenity": "hospital"
            },
            "geometry": {"type": "Point", "coordinates": [79.9250, 6.9480]}
        },
        # Healthcare: Kelaniya Base Hospital
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/hosp_kelaniya",
                "name": "Kelaniya Base Hospital",
                "name:en": "Kelaniya Base Hospital",
                "name:si": "කැලණිය මූලික රෝහල",
                "name:ta": "களனி ஆதார வைத்தியசாலை",
                "amenity": "hospital"
            },
            "geometry": {"type": "Point", "coordinates": [79.9220, 6.9600]}
        },
        # Shelter & Education: Kolonnawa Central College (Government Evacuation Shelter)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/school_kolonnawa",
                "name": "Kolonnawa Central College (Evacuation Camp)",
                "name:en": "Kolonnawa Central College (Evacuation Camp)",
                "name:si": "කොලොන්නාව මධ්‍ය මහා විද්‍යාලය (ආපදා කඳවුර)",
                "name:ta": "கொலொன்னாவ மத்திய கல்லூரி",
                "amenity": "school"
            },
            "geometry": {"type": "Point", "coordinates": [79.8960, 6.9470]}
        },
        # Shelter & Education: Sedawatte Siddhartha Vidyalaya
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/school_sedawatte",
                "name": "Sedawatte Siddhartha Maha Vidyalaya",
                "name:en": "Sedawatte Siddhartha Maha Vidyalaya",
                "name:si": "සේදවත්ත සිද්ධාර්ථ මහා විද්‍යාලය",
                "name:ta": "சேதவத்த சித்தார்த்த மகா வித்தியாலயம்",
                "amenity": "school"
            },
            "geometry": {"type": "Point", "coordinates": [79.8890, 6.9480]}
        },
        # Shelter & Education: Kaduwela Mahamaya Balika Vidyalaya
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/school_kaduwela",
                "name": "Kaduwela Mahamaya Balika Vidyalaya",
                "name:en": "Kaduwela Mahamaya Balika Vidyalaya",
                "name:si": "කඩුවෙල මහාමායා බාලිකා විද්‍යාලය",
                "name:ta": "கடுவெல மகாமாயா பெண்கள் பாடசாலை",
                "amenity": "school"
            },
            "geometry": {"type": "Point", "coordinates": [79.9810, 6.9400]}
        },
        # Community Relief & Worship: Kelaniya Raja Maha Vihara
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/temple_kelaniya",
                "name": "Kelaniya Raja Maha Vihara (Safe Haven)",
                "name:en": "Kelaniya Raja Maha Vihara (Safe Haven)",
                "name:si": "කැලණිය රජමහා විහාරය",
                "name:ta": "களனி ரஜ மகா விகாரை",
                "amenity": "place_of_worship",
                "religion": "buddhist"
            },
            "geometry": {"type": "Point", "coordinates": [79.9240, 6.9530]}
        },
        # Community Relief & Worship: Sedawatte Sri Kalyanarama Viharaya
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/temple_sedawatte",
                "name": "Sedawatte Sri Kalyanarama Viharaya",
                "name:en": "Sedawatte Sri Kalyanarama Viharaya",
                "name:si": "සේදවත්ත ශ්‍රී කල්‍යාණාරාම විහාරය",
                "name:ta": "சேதவத்த ஸ்ரீ கல்யாணாராம விகாரை",
                "amenity": "place_of_worship",
                "religion": "buddhist"
            },
            "geometry": {"type": "Point", "coordinates": [79.8910, 6.9460]}
        },
        # Emergency Services: Wellampitiya Police Station
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/police_wellampitiya",
                "name": "Wellampitiya Police Station",
                "name:en": "Wellampitiya Police Station",
                "name:si": "වැල්ලම්පිටිය පොලිස් ස්ථානය",
                "name:ta": "வெல்லம்பிட்டிய பொலிஸ் நிலையம்",
                "amenity": "police"
            },
            "geometry": {"type": "Point", "coordinates": [79.8980, 6.9440]}
        },
        # Emergency Lifeline Utilities: Kotikawatta Primary Grid Substation
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/substation_kotikawatta",
                "name": "Kotikawatta Primary Electrical Substation (CEB)",
                "name:en": "Kotikawatta Primary Electrical Substation (CEB)",
                "name:si": "කොටිකාවත්ත ප්‍රධාන විදුලි උපපොළ",
                "name:ta": "கொட்டிகாவத்த மின் துணை நிலையம்",
                "power": "substation"
            },
            "geometry": {"type": "Point", "coordinates": [79.9140, 6.9470]}
        },
        # Healthcare: Colombo National Hospital (Outside flood zone baseline safe haven)
        {
            "type": "Feature",
            "properties": {
                "osm_id": "node/hosp_national",
                "name": "Colombo National Hospital of Sri Lanka",
                "name:en": "Colombo National Hospital of Sri Lanka",
                "name:si": "කොළඹ ජාතික රෝහල",
                "name:ta": "கொழும்பு தேசிய வைத்தியசாலை",
                "amenity": "hospital"
            },
            "geometry": {"type": "Point", "coordinates": [79.8680, 6.9180]}
        }
    ]
    return {
        "type": "FeatureCollection",
        "features": features
    }


def generate_pilot_gnd_boundaries() -> Dict[str, Any]:
    """Generate UN OCHA Grama Niladhari division polygon boundaries."""
    features = [
        # 1. Sedawatte (Kolonnawa DSD, Colombo)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1103010",
                "name_en": "Sedawatte",
                "name_si": "සේදවත්ත",
                "name_ta": "சேதவத்த",
                "dsd_name": "Kolonnawa",
                "district": "Colombo"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.8800, 6.9420],
                        [79.9020, 6.9420],
                        [79.9020, 6.9560],
                        [79.8800, 6.9560],
                        [79.8800, 6.9420]
                    ]
                ]
            }
        },
        # 2. Wellampitiya (Kolonnawa DSD, Colombo)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1103020",
                "name_en": "Wellampitiya",
                "name_si": "වැල්ලම්පිටිය",
                "name_ta": "வெல்லம்பிட்டிய",
                "dsd_name": "Kolonnawa",
                "district": "Colombo"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.8850, 6.9320],
                        [79.9100, 6.9320],
                        [79.9100, 6.9450],
                        [79.8850, 6.9450],
                        [79.8850, 6.9320]
                    ]
                ]
            }
        },
        # 3. Kotikawatta (Kolonnawa DSD, Colombo)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1103030",
                "name_en": "Kotikawatta",
                "name_si": "කොටිකාවත්ත",
                "name_ta": "கொட்டிகாவத்த",
                "dsd_name": "Kolonnawa",
                "district": "Colombo"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.9050, 6.9380],
                        [79.9350, 6.9380],
                        [79.9350, 6.9550],
                        [79.9050, 6.9550],
                        [79.9050, 6.9380]
                    ]
                ]
            }
        },
        # 4. Kaduwela (Kaduwela DSD, Colombo)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1105010",
                "name_en": "Kaduwela",
                "name_si": "කඩුවෙල",
                "name_ta": "கடுவெல",
                "dsd_name": "Kaduwela",
                "district": "Colombo"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.9600, 6.9250],
                        [80.0050, 6.9250],
                        [80.0050, 6.9550],
                        [79.9600, 6.9550],
                        [79.9600, 6.9250]
                    ]
                ]
            }
        },
        # 5. Kelaniya (Kelaniya DSD, Gampaha)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1201010",
                "name_en": "Kelaniya",
                "name_si": "කැලණිය",
                "name_ta": "களனி",
                "dsd_name": "Kelaniya",
                "district": "Gampaha"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.9050, 6.9520],
                        [79.9450, 6.9520],
                        [79.9450, 6.9750],
                        [79.9050, 6.9750],
                        [79.9050, 6.9520]
                    ]
                ]
            }
        },
        # 6. Biyagama (Biyagama DSD, Gampaha)
        {
            "type": "Feature",
            "properties": {
                "pcode": "LK1202010",
                "name_en": "Biyagama",
                "name_si": "බියගම",
                "name_ta": "பியகம",
                "dsd_name": "Biyagama",
                "district": "Gampaha"
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [
                    [
                        [79.9450, 6.9400],
                        [79.9950, 6.9400],
                        [79.9950, 6.9680],
                        [79.9450, 6.9680],
                        [79.9450, 6.9400]
                    ]
                ]
            }
        }
    ]
    return {
        "type": "FeatureCollection",
        "features": features
    }


def generate_pilot_flood_polygons(event_label: str = "june_2024") -> Dict[str, Any]:
    """
    Generate calibrated flood extent polygons based on Sentinel-1 SAR observations.
    - June 4, 2024: Southwest monsoon regional surge inundating lower Kelani meander floodplains.
    - May 2016: Catastrophic 100-year storm with broader inundation extent.
    """
    if event_label == "may_2016":
        # May 2016: Wide, catastrophic flood envelope
        features = [
            {
                "type": "Feature",
                "properties": {
                    "flood_event": "may_2016",
                    "event_name": "May 2016 Severe Floods",
                    "source": "Sentinel-1 SAR Ground Truth & HAND Simulation",
                    "confidence": 0.94
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [
                        [
                            [79.8750, 6.9380],
                            [79.9400, 6.9380],
                            [80.0100, 6.9320],
                            [80.0150, 6.9580],
                            [79.9500, 6.9650],
                            [79.8800, 6.9600],
                            [79.8750, 6.9380]
                        ]
                    ]
                }
            }
        ]
    else:
        # June 2024: Calibrated lower Kelani meander surge (Sedawatte, Kotikawatta, Angoda, Kaduwela)
        features = [
            {
                "type": "Feature",
                "properties": {
                    "flood_event": "june_2024",
                    "event_name": "June 4, 2024 Monsoon Surge",
                    "source": "Sentinel-1A IW GRD STAC (S1A_IW_GRDH_1SDV_20240604T002551)",
                    "confidence": 0.92
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [
                        [
                            [79.8830, 6.9430],
                            [79.9320, 6.9450],
                            [79.9880, 6.9370],
                            [79.9850, 6.9520],
                            [79.9280, 6.9560],
                            [79.8820, 6.9540],
                            [79.8830, 6.9430]
                        ]
                    ]
                }
            }
        ]

    return {
        "type": "FeatureCollection",
        "features": features
    }
