import json
import weaviate
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field



class MovieWeaviateQuery(BaseModel):
    """Input schema for the MovieWeaviateTool."""
    query: str = Field(
        ...,
        description="The natural-language search query used to retrieve relevant movie metadata."
    )


class MovieWeaviateTool(BaseTool):
    """Tool for retrieving movie metadata from an existing Weaviate collection."""

    name: str = "MovieWeaviateTool"
    description: str = (
        "Searches the 'Movie_Metadata' Weaviate collection and returns the most relevant movie entries "
        "based on the input query."
    )
    args_schema: Type[BaseModel] = MovieWeaviateQuery

    def _run(self, query: str) -> str:
        """Perform a semantic search against the Movie_Metadata collection.

        Args:
            query (str): The query string to search for movie data.

        Returns:
            str: A JSON-formatted string of the top matching movie metadata records.
        """
        # Connect to your local Weaviate instance
        with weaviate.connect_to_local(port=8090) as client:

            # Use the existing collection — no creation, no schema changes
            movie_collection = client.collections.get("Movie_Metadata")

            response = movie_collection.query.near_text(
                query=query,
                limit=5,
                certainty=0.50 # min accepted similarity distance
            )

            results = []
            for obj in response.objects:
                results.append(obj.properties)

            
            return json.dumps(results, indent=2)
