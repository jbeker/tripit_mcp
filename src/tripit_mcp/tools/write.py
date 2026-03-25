def register_write_tools(mcp, client):

    @mcp.tool()
    async def create_trip(
        display_name: str,
        start_date: str,
        end_date: str,
        primary_location: str | None = None,
        description: str | None = None,
    ) -> dict:
        """Create a new trip. Dates should be in YYYY-MM-DD format."""
        data = {
            "display_name": display_name,
            "start_date": start_date,
            "end_date": end_date,
        }
        if primary_location:
            data["primary_location"] = primary_location
        if description:
            data["description"] = description
        return await client.create_object("trip", data)

    @mcp.tool()
    async def update_trip(
        trip_id: int,
        display_name: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        primary_location: str | None = None,
        description: str | None = None,
    ) -> dict:
        """Update an existing trip's fields."""
        data = {}
        if display_name is not None:
            data["display_name"] = display_name
        if start_date is not None:
            data["start_date"] = start_date
        if end_date is not None:
            data["end_date"] = end_date
        if primary_location is not None:
            data["primary_location"] = primary_location
        if description is not None:
            data["description"] = description
        if not data:
            return {"error": "No fields to update", "detail": "Provide at least one field to update."}
        return await client.replace_object("trip", trip_id, data)

    @mcp.tool()
    async def delete_trip(trip_id: int) -> dict:
        """Delete a trip and all its associated objects."""
        return await client.delete_object("trip", trip_id)

    @mcp.tool()
    async def create_flight(
        trip_id: int,
        segments: list[dict],
        booking_site_name: str | None = None,
        booking_site_conf_num: str | None = None,
        supplier_name: str | None = None,
        supplier_conf_num: str | None = None,
        notes: str | None = None,
    ) -> dict:
        """Create a flight reservation. Each segment needs: start_airport_code, end_airport_code, start_date, start_time, end_date, end_time, marketing_airline, marketing_flight_number."""
        data = {"trip_id": str(trip_id)}
        if booking_site_name:
            data["booking_site_name"] = booking_site_name
        if booking_site_conf_num:
            data["booking_site_conf_num"] = booking_site_conf_num
        if supplier_name:
            data["supplier_name"] = supplier_name
        if supplier_conf_num:
            data["supplier_conf_num"] = supplier_conf_num
        if notes:
            data["notes"] = notes
        if segments:
            data["Segment"] = segments
        return await client.create_object("air", data)

    @mcp.tool()
    async def create_lodging(
        trip_id: int,
        hotel_name: str,
        start_date: str,
        end_date: str,
        check_in_time: str | None = None,
        check_out_time: str | None = None,
        street_address: str | None = None,
        city: str | None = None,
        state: str | None = None,
        country: str | None = None,
        booking_site_name: str | None = None,
        booking_site_conf_num: str | None = None,
        supplier_conf_num: str | None = None,
        notes: str | None = None,
        number_of_rooms: int | None = None,
        room_type: str | None = None,
    ) -> dict:
        """Create a hotel/lodging reservation."""
        data = {
            "trip_id": str(trip_id),
            "supplier_name": hotel_name,
            "StartDateTime": {"date": start_date},
            "EndDateTime": {"date": end_date},
        }
        if check_in_time:
            data["StartDateTime"]["time"] = check_in_time
        if check_out_time:
            data["EndDateTime"]["time"] = check_out_time
        if booking_site_name:
            data["booking_site_name"] = booking_site_name
        if booking_site_conf_num:
            data["booking_site_conf_num"] = booking_site_conf_num
        if supplier_conf_num:
            data["supplier_conf_num"] = supplier_conf_num
        if notes:
            data["notes"] = notes
        if number_of_rooms:
            data["number_of_rooms"] = str(number_of_rooms)
        if room_type:
            data["room_type"] = room_type

        address_parts = {}
        if street_address:
            address_parts["address"] = street_address
        if city:
            address_parts["city"] = city
        if state:
            address_parts["state"] = state
        if country:
            address_parts["country"] = country
        if address_parts:
            data["Address"] = address_parts

        return await client.create_object("lodging", data)

    @mcp.tool()
    async def create_car(
        trip_id: int,
        vendor_name: str,
        start_date: str,
        end_date: str,
        start_time: str | None = None,
        end_time: str | None = None,
        pickup_location: str | None = None,
        dropoff_location: str | None = None,
        car_type: str | None = None,
        booking_site_name: str | None = None,
        booking_site_conf_num: str | None = None,
        supplier_conf_num: str | None = None,
        notes: str | None = None,
    ) -> dict:
        """Create a car rental reservation."""
        data = {
            "trip_id": str(trip_id),
            "supplier_name": vendor_name,
            "StartDateTime": {"date": start_date},
            "EndDateTime": {"date": end_date},
        }
        if start_time:
            data["StartDateTime"]["time"] = start_time
        if end_time:
            data["EndDateTime"]["time"] = end_time
        if pickup_location:
            data["start_location_name"] = pickup_location
        if dropoff_location:
            data["end_location_name"] = dropoff_location
        if car_type:
            data["car_type"] = car_type
        if booking_site_name:
            data["booking_site_name"] = booking_site_name
        if booking_site_conf_num:
            data["booking_site_conf_num"] = booking_site_conf_num
        if supplier_conf_num:
            data["supplier_conf_num"] = supplier_conf_num
        if notes:
            data["notes"] = notes
        return await client.create_object("car", data)

    @mcp.tool()
    async def create_object(
        object_type: str,
        trip_id: int,
        data: dict,
    ) -> dict:
        """Create any TripIt object. Valid types: air, activity, car, cruise, directions, lodging, map, note, parking, rail, restaurant, transport. The data dict is converted to XML and sent to the API."""
        data["trip_id"] = str(trip_id)
        return await client.create_object(object_type, data)

    @mcp.tool()
    async def update_object(
        object_type: str,
        object_id: int,
        data: dict,
    ) -> dict:
        """Update any TripIt object by type and ID. The data dict contains the fields to update."""
        return await client.replace_object(object_type, object_id, data)

    @mcp.tool()
    async def delete_object(object_type: str, object_id: int) -> dict:
        """Delete any TripIt object by type and ID. Valid types: air, activity, car, cruise, directions, lodging, map, note, parking, rail, restaurant, transport, trip."""
        return await client.delete_object(object_type, object_id)
