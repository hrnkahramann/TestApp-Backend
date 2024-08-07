from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
import pandas as pd
from .models import Scenario, Step
from .serializers import ScenarioSerializer, StepSerializer

class ScenarioViewSet(viewsets.ModelViewSet):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer

class StepViewSet(viewsets.ModelViewSet):
    queryset = Step.objects.all()
    serializer_class = StepSerializer

class UploadExcel(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file = request.FILES['file']
        sheet_name = request.data.get('sheet_name')

        if not sheet_name:
            return Response({"error": "Sheet name must be provided"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            xls = pd.ExcelFile(file)
            df = pd.read_excel(xls, sheet_name=sheet_name, header=2)
        except ValueError as e:
            return Response({"error": f"Error reading Excel file or sheet not found: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        
        print(df.head(10))
        print(df.columns)

        last_scenario = None

        for _, row in df.iterrows():
            vtd_madde_no = row['VTD Madde No:']  # A sütunu
            scenario_name = row['Fonksiyonlar'] if pd.notna(row['Fonksiyonlar']) else last_scenario  # B sütunu
            test_adimlari = row['Test Adımları']  # C sütunu
            kabul_kriteri = row['Kabul Kriteri']  # D sütunu
            durum = row['Durum ']  # E sütunu
            yorum = row['Yorum'] if 'Yorum' in row else ''  # F sütunu

            if pd.notna(row['Fonksiyonlar']):
                last_scenario = scenario_name

            scenario, created = Scenario.objects.get_or_create(name=scenario_name)

            try:
                Step.objects.update_or_create(
                    vtd_madde_no=vtd_madde_no,
                    defaults={
                        'scenario': scenario,
                        'testAdimlari': test_adimlari,
                        'kabulKriteri': kabul_kriteri,
                        'durum': durum,
                        'yorum': yorum,
                        'topoloji': ''  # Topoloji alanını boş bırakıyoruz

                    }
                )
            except Exception as e:
                print(f"Error saving step: {str(e)}")

        return Response({"message": "Excel file processed successfully"}, status=status.HTTP_201_CREATED)
