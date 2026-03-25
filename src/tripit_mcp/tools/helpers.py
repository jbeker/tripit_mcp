"""Helper tools for TripIt MCP server."""

from datetime import date


def register_helper_tools(mcp, client):
    """Register convenience/helper tools on the MCP server."""

    def _normalize_list(data, key):
        """TripIt returns single items as dict, not list. Normalize."""
        items = data.get(key)
        if items is None:
            return []
        if isinstance(items, dict):
            return [items]
        return items

    @mcp.tool()
    async def upcoming_trips() -> dict:
        """Get all upcoming (future) trips with their travel objects included."""
        result = await client.list_objects(
            "trip", {"past": "false", "include_objects": "true"}
        )
        if "error" in result:
            return result
        trips = _normalize_list(result, "Trip")
        return {"upcoming_trips": trips, "count": len(trips)}

    @mcp.tool()
    async def trip_summary(trip_id: int) -> dict:
        """Get a complete summary of a trip including all flights, hotels, cars, activities, and notes."""
        result = await client.get_object(
            "trip", trip_id, {"include_objects": "true"}
        )
        if "error" in result:
            return result

        return {
            "trip": result.get("Trip"),
            "flights": _normalize_list(result, "AirObject"),
            "lodgings": _normalize_list(result, "LodgingObject"),
            "cars": _normalize_list(result, "CarObject"),
            "rail": _normalize_list(result, "RailObject"),
            "activities": _normalize_list(result, "ActivityObject"),
            "notes": _normalize_list(result, "NoteObject"),
            "directions": _normalize_list(result, "DirectionsObject"),
            "restaurants": _normalize_list(result, "RestaurantObject"),
            "transport": _normalize_list(result, "TransportObject"),
            "cruises": _normalize_list(result, "CruiseObject"),
        }

    @mcp.tool()
    async def search_trips(query: str, include_past: bool = False) -> dict:
        """Search trips by keyword matching against trip names and locations."""
        params = {
            "past": "true" if include_past else "false",
            "include_objects": "true",
        }
        result = await client.list_objects("trip", params)
        if "error" in result:
            return result

        trips = _normalize_list(result, "Trip")
        query_lower = query.lower()
        matches = []
        for trip in trips:
            searchable = " ".join([
                trip.get("display_name", ""),
                trip.get("primary_location", ""),
                trip.get("primary_location_address", ""),
            ]).lower()
            if query_lower in searchable:
                matches.append(trip)

        return {"matches": matches, "count": len(matches), "query": query}

    @mcp.tool()
    async def todays_travel() -> dict:
        """Get all travel plans happening today."""
        today = date.today().isoformat()
        result = await client.list_objects(
            "trip", {"past": "false", "include_objects": "true"}
        )
        if "error" in result:
            return result

        trips = _normalize_list(result, "Trip")
        todays_items = []

        for trip in trips:
            start = trip.get("start_date", "")
            end = trip.get("end_date", "")
            if start <= today <= end:
                detail = await client.get_object(
                    "trip", int(trip["id"]), {"include_objects": "true"}
                )
                if "error" not in detail:
                    todays_items.append({
                        "trip": detail.get("Trip"),
                        "flights": _normalize_list(detail, "AirObject"),
                        "lodgings": _normalize_list(detail, "LodgingObject"),
                        "cars": _normalize_list(detail, "CarObject"),
                        "rail": _normalize_list(detail, "RailObject"),
                        "activities": _normalize_list(detail, "ActivityObject"),
                    })

        return {"date": today, "travel": todays_items, "count": len(todays_items)}
