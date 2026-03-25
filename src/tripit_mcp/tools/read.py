"""Read tools for TripIt MCP server."""


def register_read_tools(mcp, client):
    """Register read-only tools on the MCP server."""

    def _build_filters(**kwargs) -> dict:
        """Build filter params dict, excluding None values."""
        return {k: v for k, v in kwargs.items() if v is not None}

    def _normalize_list(data, key):
        """TripIt returns single items as dict, not list. Normalize."""
        items = data.get(key)
        if items is None:
            return []
        if isinstance(items, dict):
            return [items]
        return items

    @mcp.tool()
    async def list_trips(
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List all trips. Set past='true' to include past trips."""
        params = _build_filters(
            past=past, traveler=traveler, modified_since=modified_since,
            page_num=page_num, page_size=page_size, include_objects=include_objects,
        )
        result = await client.list_objects("trip", params or None)
        if "error" in result:
            return result
        trips = _normalize_list(result, "Trip")
        return {
            "trips": trips,
            "page_num": result.get("page_num"),
            "page_size": result.get("page_size"),
            "max_page": result.get("max_page"),
        }

    @mcp.tool()
    async def get_trip(trip_id: int, include_objects: str | None = None) -> dict:
        """Get detailed information about a specific trip by ID."""
        params = _build_filters(include_objects=include_objects)
        return await client.get_object("trip", trip_id, params or None)

    @mcp.tool()
    async def list_flights(
        trip_id: int | None = None,
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List all flight reservations."""
        params = _build_filters(
            trip_id=trip_id, past=past, traveler=traveler,
            modified_since=modified_since, page_num=page_num,
            page_size=page_size, include_objects=include_objects,
        )
        result = await client.list_objects("air", params or None)
        if "error" in result:
            return result
        flights = _normalize_list(result, "AirObject")
        return {
            "flights": flights,
            "page_num": result.get("page_num"),
            "page_size": result.get("page_size"),
            "max_page": result.get("max_page"),
        }

    @mcp.tool()
    async def get_flight(flight_id: int) -> dict:
        """Get detailed information about a specific flight reservation."""
        return await client.get_object("air", flight_id)

    @mcp.tool()
    async def list_lodgings(
        trip_id: int | None = None,
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List all hotel/lodging reservations."""
        params = _build_filters(
            trip_id=trip_id, past=past, traveler=traveler,
            modified_since=modified_since, page_num=page_num,
            page_size=page_size, include_objects=include_objects,
        )
        result = await client.list_objects("lodging", params or None)
        if "error" in result:
            return result
        lodgings = _normalize_list(result, "LodgingObject")
        return {
            "lodgings": lodgings,
            "page_num": result.get("page_num"),
            "page_size": result.get("page_size"),
            "max_page": result.get("max_page"),
        }

    @mcp.tool()
    async def get_lodging(lodging_id: int) -> dict:
        """Get detailed information about a specific lodging reservation."""
        return await client.get_object("lodging", lodging_id)

    @mcp.tool()
    async def list_cars(
        trip_id: int | None = None,
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List all car rental reservations."""
        params = _build_filters(
            trip_id=trip_id, past=past, traveler=traveler,
            modified_since=modified_since, page_num=page_num,
            page_size=page_size, include_objects=include_objects,
        )
        result = await client.list_objects("car", params or None)
        if "error" in result:
            return result
        cars = _normalize_list(result, "CarObject")
        return {
            "cars": cars,
            "page_num": result.get("page_num"),
            "page_size": result.get("page_size"),
            "max_page": result.get("max_page"),
        }

    @mcp.tool()
    async def get_car(car_id: int) -> dict:
        """Get detailed information about a specific car rental reservation."""
        return await client.get_object("car", car_id)

    @mcp.tool()
    async def list_rail(
        trip_id: int | None = None,
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List all rail/train reservations."""
        params = _build_filters(
            trip_id=trip_id, past=past, traveler=traveler,
            modified_since=modified_since, page_num=page_num,
            page_size=page_size, include_objects=include_objects,
        )
        result = await client.list_objects("rail", params or None)
        if "error" in result:
            return result
        rail = _normalize_list(result, "RailObject")
        return {
            "rail": rail,
            "page_num": result.get("page_num"),
            "page_size": result.get("page_size"),
            "max_page": result.get("max_page"),
        }

    @mcp.tool()
    async def get_rail(rail_id: int) -> dict:
        """Get detailed information about a specific rail reservation."""
        return await client.get_object("rail", rail_id)

    @mcp.tool()
    async def get_profile() -> dict:
        """Get the authenticated user's TripIt profile."""
        try:
            resp = await client._client.get(
                "https://api.tripit.com/v1/get/profile/format/json"
            )
            if resp.status_code != 200:
                return {"error": f"HTTP {resp.status_code}", "detail": resp.text}
            return resp.json()
        except Exception as e:
            return {"error": str(type(e).__name__), "detail": str(e)}

    @mcp.tool()
    async def list_objects_by_type(
        object_type: str,
        trip_id: int | None = None,
        past: str | None = None,
        traveler: str | None = None,
        modified_since: int | None = None,
        page_num: int | None = None,
        page_size: int | None = None,
        include_objects: str | None = None,
    ) -> dict:
        """List objects of any type. Valid types: air, activity, car, cruise, directions, lodging, map, note, parking, rail, restaurant, transport."""
        params = _build_filters(
            trip_id=trip_id, past=past, traveler=traveler,
            modified_since=modified_since, page_num=page_num,
            page_size=page_size, include_objects=include_objects,
        )
        return await client.list_objects(object_type, params or None)

    @mcp.tool()
    async def get_object_by_type(object_type: str, object_id: int) -> dict:
        """Get a specific object by type and ID. Valid types: air, activity, car, cruise, directions, lodging, map, note, parking, rail, restaurant, transport."""
        return await client.get_object(object_type, object_id)
