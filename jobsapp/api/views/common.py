from rest_framework import viewsets
from rest_framework.generics import ListAPIView
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q
from django.http import JsonResponse
import json
import os

from jobsapp.api.serializers import JobSerializer
from jobsapp.models import Job


class JobViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobSerializer
    queryset = serializer_class.Meta.model.objects.unfilled()
    permission_classes = [AllowAny]


class SearchApiView(ListAPIView):
    serializer_class = JobSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        if "location" in self.request.GET and "position" in self.request.GET:
            return self.serializer_class.Meta.model.objects.unfilled(
                location__contains=self.request.GET["location"],
                title__contains=self.request.GET["position"],
            )
        else:
            return self.serializer_class.Meta.model.objects.unfilled()


class JobTitleAutocompleteAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.GET.get("q", "").strip()
        if len(query) < 2:
            return Response([])

        # Get unique job titles that match the query (case-insensitive)
        titles = (
            Job.objects.filter(Q(title__icontains=query) & Q(filled=False))
            .values_list("title", flat=True)
            .distinct()[:10]
        )

        # Return as list
        return Response(list(titles))


class LocationAutocompleteAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        query = request.GET.get("q", "").strip().lower()
        if len(query) < 2:
            return Response([])

        # Load Indian locations from JSON file
        try:
            static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "static", "data")
            locations_file = os.path.join(static_dir, "indian_locations.json")

            with open(locations_file, "r", encoding="utf-8") as f:
                all_locations = json.load(f)

            # Filter locations that contain the query
            matching_locations = []
            for location in all_locations:
                if query in location.lower():
                    matching_locations.append(location)

            # Limit to 10 results
            return Response(matching_locations[:10])

        except FileNotFoundError:
            # Fallback to basic locations if file doesn't exist
            fallback_locations = [
                "Mumbai",
                "Delhi",
                "Bangalore",
                "Chennai",
                "Kolkata",
                "Pune",
                "Ahmedabad",
                "Jaipur",
                "Surat",
                "Lucknow",
                "Kanpur",
                "Nagpur",
                "Indore",
                "Thane",
                "Bhopal",
                "Visakhapatnam",
                "Pimpri-Chinchwad",
                "Patna",
                "Vadodara",
                "Ghaziabad",
                "Ludhiana",
                "Agra",
                "Nashik",
                "Faridabad",
                "Meerut",
                "Rajkot",
                "Kalyan-Dombivali",
                "Vasai-Virar",
                "Varanasi",
                "Srinagar",
                "Aurangabad",
                "Dhanbad",
                "Amritsar",
                "Navi Mumbai",
                "Allahabad",
                "Howrah",
                "Ranchi",
                "Gwalior",
                "Jabalpur",
                "Coimbatore",
                "Vijayawada",
                "Jodhpur",
                "Madurai",
                "Raipur",
                "Kota",
                "Chandigarh",
                "Guwahati",
                "Solapur",
                "Hubli",
                "Bareilly",
                "Moradabad",
                "Mysore",
                "Gurgaon",
                "Aligarh",
                "Jalandhar",
                "Tiruchirappalli",
                "Bhubaneswar",
                "Salem",
                "Warangal",
                "Guntur",
                "Bhiwandi",
                "Saharanpur",
                "Gorakhpur",
                "Bikaner",
                "Amravati",
                "Noida",
                "Jamshedpur",
                "Bhilai",
                "Cuttack",
                "Firozabad",
                "Kochi",
                "Bhavnagar",
                "Dehradun",
                "Durgapur",
                "Asansol",
                "Nanded",
                "Kolhapur",
                "Ajmer",
                "Gulbarga",
                "Jamnagar",
                "Ujjain",
                "Loni",
                "Siliguri",
                "Jhansi",
                "Ulhasnagar",
                "Nellore",
                "Jammu",
                "Sangli-Miraj",
                "Belgaum",
                "Mangalore",
                "Ambattur",
                "Tirunelveli",
                "Malegaon",
                "Gaya",
                "Jalgaon",
                "Udaipur",
                "Maheshtala",
                "Tiruppur",
                "Davanagere",
                "Kozhikode",
                "Akola",
                "Rajpur Sonarpur",
                "Bokaro",
                "South Dumdum",
                "Bellary",
                "Patiala",
                "Gopalpur",
                "Agartala",
                "Bhagalpur",
                "Muzaffarnagar",
                "Bhatpara",
                "Panihati",
                "Latur",
                "Dhule",
                "Tirupati",
                "Rohtak",
                "Korba",
                "Bhilwara",
                "Berhampur",
                "Muzaffarpur",
                "Ahmednagar",
                "Mathura",
                "Kollam",
                "Avadi",
                "Kadapa",
                "Kamarhati",
                "Sambalpur",
                "Bilaspur",
                "Shahjahanpur",
                "Satara",
                "Bijapur",
                "Rampur",
                "Shorapur",
                "Chandrapur",
                "Junagadh",
                "Thrissur",
                "Alwar",
                "Bardhaman",
                "Kulti",
                "Parbhani",
                "Tumkur",
                "Khammam",
                "Ozhukarai",
                "Bihar Sharif",
                "Panipat",
                "Darbhanga",
                "Bally",
                "Aizawl",
                "Dewas",
                "Ichalkaranji",
                "Karnal",
                "Bathinda",
                "Jalna",
                "Eluru",
                "Barasat",
                "Kirari Suleman Nagar",
                "Purnia",
                "Satna",
                "Mau",
                "Sonipat",
                "Farrukhabad",
                "Sagar",
                "Rourkela",
                "Durg",
                "Imphal",
                "Ratlam",
                "Hapur",
                "Arrah",
                "Anantapur",
                "Karimnagar",
                "Etawah",
                "Ambernath",
                "North Dumdum",
                "Bharatpur",
                "Begusarai",
                "New Delhi",
                "Gandhidham",
                "Baranagar",
                "Tiruvottiyur",
                "Sikar",
                "Thoothukudi",
                "Rewa",
                "Mirzapur",
                "Raichur",
                "Pali",
                "Ramagundam",
                "Haridwar",
                "Vijayanagaram",
                "Katihar",
                "Nagercoil",
                "Sri Ganganagar",
                "Karawal Nagar",
                "Mango",
                "Thanjavur",
                "Bulandshahr",
                "Uluberia",
                "Katni",
                "Sambhal",
                "Singrauli",
                "Nadiad",
                "Secunderabad",
                "Naihati",
                "Yamunanagar",
                "Bidhan Nagar",
                "Pallavaram",
                "Bidar",
                "Munger",
                "Panchkula",
                "Burhanpur",
                "Raurkela Industrial Township",
                "Kharagpur",
                "Dindigul",
                "Gandhinagar",
                "Hospet",
                "Nangloi Jat",
                "Malda",
                "Ongole",
                "Deoghar",
                "Chapra",
                "Haldia",
                "Khandwa",
                "Nandyal",
                "Morena",
                "Amroha",
                "Anand",
                "Bhind",
                "Bhalswa Jahangir Pur",
                "Madhyamgram",
                "Bhiwani",
                "Berhampore",
                "Ambala",
                "Morbi",
                "Fatehpur",
                "Raebareli",
                "Khora",
                "Chittoor",
                "Bhusawal",
                "Orai",
                "Bahraich",
                "Phusro",
                "Vellore",
                "Mehsana",
                "Raiganj",
                "Sirsa",
                "Danapur",
                "Serampore",
                "Sultan Pur Majra",
                "Guna",
                "Jaunpur",
                "Panvel",
                "Shivpuri",
                "Surendranagar Dudhrej",
                "Unnao",
                "Chinsurah",
                "Alappuzha",
                "Kottayam",
                "Machilipatnam",
                "Shimla",
                "Adoni",
                "Udupi",
                "Tenali",
                "Proddatur",
                "Saharsa",
                "Hindupur",
                "Sasaram",
                "Hajipur",
                "Bhimavaram",
                "Kumbakonam",
                "Visnagar",
                "Shimoga",
                "Chandannagar",
                "Vidisha",
                "Bettiah",
                "Nandurbar",
                "Cuddalore",
                "Mohali",
                "Bharuch",
                "Raigarh",
                "Sindhudurg",
                "Wardha",
                "Ranga Reddy",
                "Perambalur",
                "Dindori",
                "Valsad",
                "Khargone",
                "Giridih",
                "Krishnagiri",
                "Udgir",
                "Kothagudem",
                "Haldwani",
                "Anantnag",
                "Balasore",
                "Rajapalayam",
                "Mahbubnagar",
                "Vizianagaram",
                "Palwal",
                "Modinagar",
                "Machhlishahr",
                "Nandgaon",
                "Pilibhit",
                "Baghpat",
                "Anantapuram",
                "Shillong",
                "Ballia",
            ]

            matching_locations = [loc for loc in fallback_locations if query in loc.lower()]
            return Response(matching_locations[:10])
