import { useEffect, useState } from "react";
import { useParams } from "react-router";
import { RecordField } from "@/components/record/RecordField";
import { RecordLayout } from "@/components/record/RecordLayout";
import { RecordSection } from "@/components/record/RecordSection";
import { RelatedRecords } from "@/components/record/RelatedRecords";
import type { CatalogEditionDetailResponse } from "@/responses";

export function CatalogEdition() {
	const { id } = useParams();
	const [record, setRecord] = useState<CatalogEditionDetailResponse>();

	useEffect(() => {
		fetch(`/books/api/catalog/editions/${id}`)
			.then((response) => response.json())
			.then((data) => setRecord(data))
			.catch((error) => console.log(error));
	}, [id]);

	if (!record) {
		return <p>Loading...</p>;
	}

	const inputs = <RelatedRecords title="← Processed" records={[]} />;
	const outputs = null;
	const actions = null;

	return (
		<RecordLayout
			type="Catalog Edition"
			name={record.title}
			subtitle={null}
			actions={actions}
			inputs={inputs}
			outputs={outputs}
		>
			<RecordSection title="Details">
				<RecordField label="ID">{record.id}</RecordField>
				<RecordField label="Title">{record.title}</RecordField>
				<RecordField label="Description">{record.description}</RecordField>
				<RecordField label="Year Published">
					{record.year_published}
				</RecordField>
				<RecordField label="Pages">{record.pages}</RecordField>
			</RecordSection>
		</RecordLayout>
	);
}
