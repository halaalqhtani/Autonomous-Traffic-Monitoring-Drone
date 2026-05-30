import asyncio
from mavsdk import System
from mavsdk.core import ConnectionState
from mavsdk.mission import MissionItem, MissionPlan
from ultralytics import YOLO
import cv2
model = YOLO("yolov8n.pt")

# POSITION TELEMETRY

async def position(drone: System):
    # this func means everytime i get an update on the location send it to me
    async for position in drone.telemetry.position():
        print(f"position are: {position}")



# MONITORING MODE

async def monitoring_mode():

    print("Monitoring mode started...")

    while True:

        print("Scanning vehicles...")
        
        await asyncio.sleep(3)

        print("Checking seatbelt violations...")
        
        await asyncio.sleep(3)

        print("Checking speed violations...")
        
        await asyncio.sleep(3)


# BATTERY TELEMETRY

async def battery(drone: System):
    # watching the battery life time
    async for battery in drone.telemetry.battery():
        print(f"battery life are: {battery.remaining_percent}")




async def in_air(drone: System):
    # this func to WATCH the status
    async for in_air in drone.telemetry.in_air():
        # printing the situation
        print(in_air)

# CAMERA STREAM

async def camera_stream():

    print("Camera stream started...")

    while True:

        print("Capturing frames...")

        await asyncio.sleep(2)

        print("Scanning road vehicles...")

        await asyncio.sleep(2)

        print("Sending frames to monitoring system...")

        await asyncio.sleep(2)



# YOLO DETECTION

async def yolo_detection():

    print("YOLO detection started...")

    cap = cv2.VideoCapture("traffic_video.mp4")

    while True:

        ret, frame = cap.read()

        if not ret:
            print("Video ended...")
            cap.release()
            break

        # sending frame to yolo model
        results = model(frame)

        print("Analyzing traffic vehicles...")

        print(results[0].boxes)

        await asyncio.sleep(1)



async def patrol_mission(drone: System, absolute_latitude, absolute_longitude):

    mission_items = [

        MissionItem(
            absolute_latitude - 10 * 1e-5,
            absolute_longitude,
            5.0,
            5.0,
            True,
            float('nan'),
            float('nan'),
            MissionItem.CameraAction.NONE,
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            MissionItem.VehicleAction.NONE
        ),

        MissionItem(
            absolute_latitude - 10 * 1e-5,
            absolute_longitude + 10 * 1e-5,
            5.0,
            5.0,
            True,
            float('nan'),
            float('nan'),
            MissionItem.CameraAction.NONE,
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            MissionItem.VehicleAction.NONE
        ),

        MissionItem(
            absolute_latitude - 20 * 1e-5,
            absolute_longitude + 10 * 1e-5,
            5.0,
            5.0,
            True,
            float('nan'),
            float('nan'),
            MissionItem.CameraAction.NONE,
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            float('nan'),
            MissionItem.VehicleAction.NONE
        )
    ]

    mission_plan = MissionPlan(mission_items)

    print("Uploading mission...")
    await drone.mission.upload_mission(mission_plan)

    print("Starting mission...")
    await drone.mission.start_mission()
    async for mission_progress in drone.mission.mission_progress():

        print(
            f"Mission progress: "
            f"{mission_progress.current}/"
            f"{mission_progress.total}"
        )

        if mission_progress.current == mission_progress.total:
            print("Mission finished")
            break


async def run():

    drone = System()
    await drone.connect(system_address="udp://:14540")
    
    async for connection in drone.core.connection_state():
        print(f"connection status: {connection.is_connected}")

        if connection.is_connected:
            print("drone connected")
            break

    async for health in drone.telemetry.health():
        print(f"GPS ready:{health.is_global_position_ok}")
        if health.is_global_position_ok:
            print("drone is ready to fly")
            break

    home = await anext(drone.telemetry.home())

    print(f"drone home{home}")

    absolute_latitude = home.latitude_deg
    absolute_longitude = home.longitude_deg

    await drone.action.arm()

    await asyncio.sleep(10)

    async for armed in drone.telemetry.armed():
        print(f"armed: {armed}")

        if armed:
            print("Drone armed!")
            break

    await drone.action.takeoff()

    async for state in drone.telemetry.landed_state():
        print(f"after takeoff state: {state}")

        if state == state.IN_AIR:
            print("Drone took off!")
            break

    pos_task = asyncio.create_task(position(drone))
    bat_task = asyncio.create_task(battery(drone))
    air_task = asyncio.create_task(in_air(drone))

    monitor_task = asyncio.create_task(monitoring_mode())
    camera_task = asyncio.create_task(camera_stream())
    yolo_task = asyncio.create_task(yolo_detection())



    await patrol_mission(
        drone,
        absolute_latitude,
        absolute_longitude
    )

    await asyncio.sleep(5)

    pos_task.cancel()
    bat_task.cancel()
    air_task.cancel()

    monitor_task.cancel()
    camera_task.cancel()
    yolo_task.cancel()

    await drone.action.land()

   

asyncio.run(run())