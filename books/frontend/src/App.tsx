import { Link } from "react-router";
import { BrandMark } from "@/components/layout/BrandMark";
import { BrowserRouter, Route, Routes } from "react-router";
import { Catalog } from "@/components/core/Catalog";
import { CatalogAuthor } from "@/components/core/CatalogAuthor";
import { CatalogAuthors } from "@/components/core/CatalogAuthors";
import { CatalogEdition } from "@/components/core/CatalogEdition";
import { CatalogEditions } from "@/components/core/CatalogEditions";
import { CatalogWork } from "@/components/core/CatalogWork";
import { CatalogWorks } from "@/components/core/CatalogWorks";
import { ProcessedRecord } from "@/components/core/ProcessedRecord";
import { ProcessedRecords } from "@/components/core/ProcessedRecords";
import { ProvenanceRecord } from "@/components/core/ProvenanceRecord";
import { ProvenanceRecords } from "@/components/core/ProvenanceRecords";
import { File } from "./components/core/File";
import { Files } from "./components/core/Files";
import { Import } from "./components/core/Import";
import { Imports } from "./components/core/Imports";
import { MenuCrumb } from "./MenuCrumb";

function App() {
	return (
		<BrowserRouter>
			<div className="min-w-[1104px]">
				<header className="mx-auto w-[1040px] border-b pb-6 pt-7">
					<div className="mb-6 flex items-center justify-between">
						<Link
							to="/files"
							className="flex items-center gap-2.5 text-base font-semibold tracking-tight text-foreground"
						>
							<BrandMark />
							bookadmin
						</Link>
						<span className="font-mono text-[11px] uppercase tracking-widest text-muted-foreground">
							Book catalog administration
						</span>
					</div>
					<MenuCrumb />
				</header>

				<main className="mx-auto w-[1040px] py-8">
					<Routes>
						<Route path="/files" element={<Files />} />
						<Route path="/files/:provider/:filename" element={<File />} />
						<Route path="/imports" element={<Imports />} />
						<Route path="/imports/:id" element={<Import />} />
						<Route path="/provenance/" element={<ProvenanceRecords />} />
						<Route path="/provenance/:id" element={<ProvenanceRecord />} />
						<Route path="/processed/" element={<ProcessedRecords />} />
						<Route path="/processed/:type/:id" element={<ProcessedRecord />} />
						<Route path="/catalog/authors" element={<CatalogAuthors />} />
						<Route path="/catalog/authors/:id" element={<CatalogAuthor />} />
						<Route path="/catalog/works" element={<CatalogWorks />} />
						<Route path="/catalog/works/:id" element={<CatalogWork />} />
						<Route path="/catalog/editions" element={<CatalogEditions />} />
						<Route path="/catalog/editions/:id" element={<CatalogEdition />} />
						<Route path="/catalog" element={<Catalog />} />
					</Routes>
				</main>
			</div>
		</BrowserRouter>
	);
}

export default App;
