import { Link } from "react-router";

export function Catalog() {
	return (
		<ul>
			<li>
				<Link to="/catalog/authors">authors</Link>
			</li>
			<li>
				<Link to="/catalog/works">works</Link>
			</li>
			<li>
				<Link to="/catalog/editions">editions</Link>
			</li>
		</ul>
	);
}
