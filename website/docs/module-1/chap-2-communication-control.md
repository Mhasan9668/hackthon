---
sidebar_position: 3
description: Learn to work with nodes, topics, services, and actions, understanding data flow from sensors to actuators, and bridging Python AI agents to robot controllers using rclpy.
---

# Chapter 2: Communication & Control in ROS 2

## Learning Objectives

After completing this chapter, you will be able to:
- Work with nodes, topics, services, and actions in ROS 2
- Understand data flow from sensors to actuators
- Bridge Python AI agents to robot controllers using rclpy
- Implement a simple publisher-subscriber pattern
- Understand how AI algorithms can influence robot physical actions

## Understanding ROS 2 Communication Patterns

ROS 2 offers four primary communication patterns that enable different types of interactions between nodes:

### 1. Topics (Publish/Subscribe)

Topics implement an asynchronous, many-to-many communication pattern. Publishers send messages to a topic, and subscribers receive messages from the same topic. This is ideal for streaming data like sensor readings or robot state.

### 2. Services (Request/Response)

Services provide synchronous, one-to-one communication. A client sends a request and waits for a response from a server. This is suitable for operations that have a clear input/output relationship.

### 3. Actions (Goal/Result/Feedback)

Actions are used for long-running tasks that may provide ongoing feedback. They're ideal for navigation, manipulation, or any task that takes time and may need to be preempted.

### 4. Parameters

Parameters provide a way to configure nodes with static or slowly-changing values that can be adjusted at runtime.

## Data Flow: From Sensors to Actuators

The communication patterns in ROS 2 enable a structured flow of information through a robotic system:

1. **Sensing**: Sensors publish data to topics (e.g., camera images, laser scans, IMU readings)
2. **Processing**: Algorithms consume sensor data and produce decisions or commands
3. **Actuation**: Controllers receive commands and drive actuators (motors, servos, grippers)

This flow can be linear, but often forms complex graphs with multiple feedback loops and parallel processing streams.

## Working with Nodes, Topics, Services, and Actions

### Nodes

A node is an executable that uses ROS 2 to communicate with other nodes. Each node should perform a specific function and communicate through topics, services, or actions.

### Topics Example

```
Publisher Node -> Topic -> Subscriber Node
Sensor Driver -> /sensor_data -> Processing Node
```

### Services Example

```
Client Node -> Request -> Server Node -> Response -> Client Node
Navigation Request -> /move_base -> Controller -> Result -> Requester
```

### Actions Example

```
Client -> Goal -> Action Server
Client <- Feedback <- Action Server
Client <- Result <- Action Server
```

## Bridging Python AI Agents to Robot Controllers

One of the powerful aspects of ROS 2 is the ability to connect high-level AI algorithms written in Python with low-level robot controllers. The `rclpy` library provides Python bindings to the ROS 2 client library.

### Basic Structure of an AI-Agent-to-Controller Bridge

1. **AI Agent**: Implements decision-making algorithms (path planning, learning, etc.)
2. **Bridge Node**: Translates between AI outputs and ROS 2 messages
3. **Robot Controller**: Receives ROS 2 commands and controls hardware

This architecture allows for rapid prototyping of AI algorithms while maintaining reliable hardware interfaces.

## Practical Implementation Considerations

- Message synchronization between different rates
- Handling of message loss or delays
- Error handling and graceful degradation
- Real-time constraints for safety-critical applications

## Code Examples

### Simple Publisher Node (Python)
```python
import rclpy
from std_msgs.msg import String

def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node('publisher_node')
    publisher = node.create_publisher(String, 'topic_name', 10)

    msg = String()
    msg.data = 'Hello, ROS 2!'
    publisher.publish(msg)

    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

### Simple Subscriber Node (Python)
```python
import rclpy
from std_msgs.msg import String

def callback(msg):
    print(f'Received: {msg.data}')

def main(args=None):
    rclpy.init(args=args)
    node = rclpy.create_node('subscriber_node')
    subscriber = node.create_subscription(
        String, 'topic_name', callback, 10)

    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
```

## Summary

Understanding these communication patterns is crucial for designing effective robotic systems. The flexibility of ROS 2 communication allows for a wide variety of architectural patterns, from simple reactive behaviors to complex cognitive systems.