from django.urls import path

from pipeline.apis.api_provenance import provenance_api

from .apis.api_catalog import catalog_api
from .apis.api_decision import decision_api
from .apis.api_files import file_api
from .apis.api_identify import identitymapping_api
from .apis.api_imports import import_api
from .apis.api_processed import process_api

app_name = "pipeline"
urlpatterns = [
    path("api/files/", file_api.urls),
    path("api/imports/", import_api.urls),
    path("api/processed/", process_api.urls),
    path("api/provenance/", provenance_api.urls),
    path("api/identitymapping/", identitymapping_api.urls),
    path("api/decision/", decision_api.urls),
    path("api/catalog/", catalog_api.urls),
]
