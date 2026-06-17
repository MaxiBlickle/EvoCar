/*
 * EvoCar ESP32 Firmware
 * Main firmware for 2-wheel differential drive robot
 * 
 * Hardware:
 * - ESP32 microcontroller
 * - TB6612FNG motor driver
 * - 2x DC motors with encoders
 * - MPU6050 IMU
 * - INA219 current sensor (optional)
 * 
 * Connections:
 * GPIO Pins (configurable):
 * - Motor driver IN1: GPIO 25
 * - Motor driver IN2: GPIO 26
 * - Motor driver IN3: GPIO 27
 * - Motor driver IN4: GPIO 32
 * - Motor driver STBY: GPIO 33
 * - Encoder Left: GPIO 34
 * - Encoder Right: GPIO 35
 * - I2C SDA: GPIO 21
 * - I2C SCL: GPIO 22
 */

#include <Wire.h>
#include <MPU6050.h>
#include <Adafruit_INA219.h>

// ============ PIN DEFINITIONS ============
#define LEFT_MOTOR_IN1 25
#define LEFT_MOTOR_IN2 26
#define RIGHT_MOTOR_IN1 27
#define RIGHT_MOTOR_IN2 32
#define MOTOR_STBY 33
#define ENCODER_LEFT 34
#define ENCODER_RIGHT 35

// ============ SENSOR OBJECTS ============
MPU6050 mpu;
Adafruit_INA219 ina219;

// ============ STATE VARIABLES ============
volatile long encoder_left_count = 0;
volatile long encoder_right_count = 0;

// Sensor data
struct {
    float accel_x, accel_y, accel_z;
    float gyro_x, gyro_y, gyro_z;
    float current_ma;
    long encoder_left, encoder_right;
} sensor_data;

// PID control variables
struct {
    float target_speed_left = 0.0;
    float target_speed_right = 0.0;
    float actual_speed_left = 0.0;
    float actual_speed_right = 0.0;
} motor_control;

// ============ CONFIGURATION ============
const float GEAR_RATIO = 1.0;  // Adjust based on your motor
const float WHEEL_RADIUS = 0.03;  // meters
const float ENCODER_TICKS_PER_REV = 20.0;
const unsigned long SENSOR_UPDATE_INTERVAL = 50;  // ms
unsigned long last_sensor_update = 0;

// ============ FUNCTION DECLARATIONS ============
void IRAM_ATTR encoder_left_isr();
void IRAM_ATTR encoder_right_isr();
void init_motors();
void init_sensors();
void update_sensors();
void set_motor_speed(int left_speed, int right_speed);
void parse_command(String cmd);

// ============ SETUP ============
void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("\n\nEvoCar ESP32 Firmware Starting...");
    
    // Initialize I2C
    Wire.begin();
    
    // Initialize motors
    init_motors();
    
    // Initialize sensors
    init_sensors();
    
    // Setup encoder interrupts
    attachInterrupt(digitalPinToInterrupt(ENCODER_LEFT), encoder_left_isr, RISING);
    attachInterrupt(digitalPinToInterrupt(ENCODER_RIGHT), encoder_right_isr, RISING);
    
    Serial.println("Setup complete. Waiting for commands...");
    Serial.println("Commands: MOTOR <left> <right> | READ | RESET");
}

// ============ LOOP ============
void loop() {
    // Update sensors periodically
    if (millis() - last_sensor_update > SENSOR_UPDATE_INTERVAL) {
        update_sensors();
        last_sensor_update = millis();
    }
    
    // Handle serial commands
    if (Serial.available()) {
        String cmd = Serial.readStringUntil('\n');
        cmd.trim();
        parse_command(cmd);
    }
    
    delay(10);
}

// ============ INTERRUPT HANDLERS ============
void IRAM_ATTR encoder_left_isr() {
    encoder_left_count++;
}

void IRAM_ATTR encoder_right_isr() {
    encoder_right_count++;
}

// ============ MOTOR CONTROL ============
void init_motors() {
    pinMode(LEFT_MOTOR_IN1, OUTPUT);
    pinMode(LEFT_MOTOR_IN2, OUTPUT);
    pinMode(RIGHT_MOTOR_IN1, OUTPUT);
    pinMode(RIGHT_MOTOR_IN2, OUTPUT);
    pinMode(MOTOR_STBY, OUTPUT);
    
    digitalWrite(MOTOR_STBY, HIGH);  // Enable driver
    digitalWrite(LEFT_MOTOR_IN1, LOW);
    digitalWrite(LEFT_MOTOR_IN2, LOW);
    digitalWrite(RIGHT_MOTOR_IN1, LOW);
    digitalWrite(RIGHT_MOTOR_IN2, LOW);
    
    Serial.println("Motors initialized");
}

void set_motor_speed(int left_speed, int right_speed) {
    // left_speed, right_speed: -255 to 255
    
    motor_control.target_speed_left = left_speed;
    motor_control.target_speed_right = right_speed;
    
    // Left motor
    if (left_speed > 0) {
        digitalWrite(LEFT_MOTOR_IN1, HIGH);
        digitalWrite(LEFT_MOTOR_IN2, LOW);
        analogWrite(LEFT_MOTOR_IN1, constrain(left_speed, 0, 255));
    } else if (left_speed < 0) {
        digitalWrite(LEFT_MOTOR_IN1, LOW);
        digitalWrite(LEFT_MOTOR_IN2, HIGH);
        analogWrite(LEFT_MOTOR_IN2, constrain(-left_speed, 0, 255));
    } else {
        digitalWrite(LEFT_MOTOR_IN1, LOW);
        digitalWrite(LEFT_MOTOR_IN2, LOW);
    }
    
    // Right motor
    if (right_speed > 0) {
        digitalWrite(RIGHT_MOTOR_IN1, HIGH);
        digitalWrite(RIGHT_MOTOR_IN2, LOW);
        analogWrite(RIGHT_MOTOR_IN1, constrain(right_speed, 0, 255));
    } else if (right_speed < 0) {
        digitalWrite(RIGHT_MOTOR_IN1, LOW);
        digitalWrite(RIGHT_MOTOR_IN2, HIGH);
        analogWrite(RIGHT_MOTOR_IN2, constrain(-right_speed, 0, 255));
    } else {
        digitalWrite(RIGHT_MOTOR_IN1, LOW);
        digitalWrite(RIGHT_MOTOR_IN2, LOW);
    }
}

// ============ SENSOR INITIALIZATION ============
void init_sensors() {
    // Initialize MPU6050
    if (!mpu.begin(MPU6050_I2CADDR_DEFAULT)) {
        Serial.println("ERROR: MPU6050 not found!");
    } else {
        mpu.setAccelerometerRange(MPU6050_RANGE_16_G);
        mpu.setGyroRange(MPU6050_RANGE_250_DEG);
        mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
        Serial.println("MPU6050 initialized");
    }
    
    // Initialize INA219
    if (!ina219.begin()) {
        Serial.println("WARNING: INA219 not found (optional)");
    } else {
        Serial.println("INA219 initialized");
    }
}

// ============ SENSOR UPDATES ============
void update_sensors() {
    // Read MPU6050
    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);
    
    sensor_data.accel_x = a.acceleration.x;
    sensor_data.accel_y = a.acceleration.y;
    sensor_data.accel_z = a.acceleration.z;
    sensor_data.gyro_x = g.gyro.x;
    sensor_data.gyro_y = g.gyro.y;
    sensor_data.gyro_z = g.gyro.z;
    
    // Read INA219 (if present)
    sensor_data.current_ma = ina219.getCurrent_mA();
    
    // Update encoder counts
    sensor_data.encoder_left = encoder_left_count;
    sensor_data.encoder_right = encoder_right_count;
    
    // Calculate motor speeds (rad/s)
    static long last_encoder_left = 0, last_encoder_right = 0;
    long delta_left = encoder_left_count - last_encoder_left;
    long delta_right = encoder_right_count - last_encoder_right;
    
    motor_control.actual_speed_left = (delta_left / ENCODER_TICKS_PER_REV * 2 * 3.14159) / (SENSOR_UPDATE_INTERVAL / 1000.0);
    motor_control.actual_speed_right = (delta_right / ENCODER_TICKS_PER_REV * 2 * 3.14159) / (SENSOR_UPDATE_INTERVAL / 1000.0);
    
    last_encoder_left = encoder_left_count;
    last_encoder_right = encoder_right_count;
}

// ============ COMMAND PARSING ============
void parse_command(String cmd) {
    if (cmd.startsWith("MOTOR")) {
        // Format: MOTOR <left> <right>
        int space1 = cmd.indexOf(' ');
        int space2 = cmd.indexOf(' ', space1 + 1);
        
        int left_speed = cmd.substring(space1 + 1, space2).toInt();
        int right_speed = cmd.substring(space2 + 1).toInt();
        
        set_motor_speed(left_speed, right_speed);
        Serial.printf("OK: Motor speeds set to L:%d R:%d\n", left_speed, right_speed);
        
    } else if (cmd == "READ") {
        // Send all sensor data as JSON
        Serial.printf(
            "{\"accel\":[%.2f,%.2f,%.2f],"
            "\"gyro\":[%.2f,%.2f,%.2f],"
            "\"current\":%.1f,"
            "\"enc_l\":%ld,"
            "\"enc_r\":%ld,"
            "\"motor_l\":%.2f,"
            "\"motor_r\":%.2f}\n",
            sensor_data.accel_x, sensor_data.accel_y, sensor_data.accel_z,
            sensor_data.gyro_x, sensor_data.gyro_y, sensor_data.gyro_z,
            sensor_data.current_ma,
            sensor_data.encoder_left,
            sensor_data.encoder_right,
            motor_control.actual_speed_left,
            motor_control.actual_speed_right
        );
        
    } else if (cmd == "RESET") {
        encoder_left_count = 0;
        encoder_right_count = 0;
        set_motor_speed(0, 0);
        Serial.println("OK: Reset complete");
        
    } else {
        Serial.println("ERROR: Unknown command");
    }
}
