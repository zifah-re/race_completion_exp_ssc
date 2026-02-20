import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import interp1d


class VelocityPIDController:
    """PID controller for tracking a velocity profile."""
    
    def __init__(self, kp=0.5, ki=0.1, kd=0.2, max_accel=3.0, min_accel=-5.0):
        """
        Initialize PID controller.
        
        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
            max_accel: Maximum acceleration (m/s²)
            min_accel: Minimum acceleration (m/s²)
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.max_accel = max_accel
        self.min_accel = min_accel
        
        # PID state
        self.integral_error = 0.0
        self.prev_error = 0.0
        
    def reset(self):
        """Reset PID state."""
        self.integral_error = 0.0
        self.prev_error = 0.0
        
    def compute(self, target_velocity, current_velocity, dt):
        """
        Compute acceleration command using PID control.
        
        Args:
            target_velocity: Desired velocity (m/s)
            current_velocity: Current velocity (m/s)
            dt: Time step (s)
            
        Returns:
            acceleration: Commanded acceleration (m/s²)
        """
        # Calculate error
        error = target_velocity - current_velocity
        
        # Proportional term
        p_term = self.kp * error
        
        # Integral term (with anti-windup)
        self.integral_error += error * dt
        i_term = self.ki * self.integral_error
        
        # Derivative term
        d_term = self.kd * (error - self.prev_error) / dt if dt > 0 else 0.0
        
        # Calculate acceleration
        acceleration = p_term + i_term + d_term
        
        # Apply acceleration limits
        acceleration = np.clip(acceleration, self.min_accel, self.max_accel)
        
        # Anti-windup: If we're saturated, reduce integral
        if acceleration == self.max_accel or acceleration == self.min_accel:
            self.integral_error -= error * dt * 0.5
            
        self.prev_error = error
        
        return acceleration


class VelocityProfileTracker:
    """Track a low-resolution velocity profile using interpolation and PID control."""
    
    def __init__(self, distance_array, velocity_array, dt=0.1):
        """
        Initialize velocity profile tracker.
        
        Args:
            distance_array: Array of distances (m)
            velocity_array: Array of target velocities at each distance (m/s)
            dt: Simulation time step (s)
        """
        self.dt = dt
        
        # Create interpolation function
        self.velocity_interpolator = interp1d(
            distance_array, 
            velocity_array, 
            kind='linear',
            bounds_error=False,
            fill_value=(velocity_array[0], velocity_array[-1])
        )
        
        self.total_distance = distance_array[-1]
        
    def get_target_velocity(self, distance):
        """Get interpolated target velocity at given distance."""
        return float(self.velocity_interpolator(distance))
    
    def simulate(self, controller, initial_velocity=0.0):
        """
        Simulate vehicle following the velocity profile.
        
        Args:
            controller: VelocityPIDController instance
            initial_velocity: Starting velocity (m/s)
            
        Returns:
            dict with simulation results
        """
        controller.reset()
        
        # Initialize state
        time = 0.0
        distance = 0.0
        velocity = initial_velocity
        
        # Storage for results
        times = [time]
        distances = [distance]
        velocities = [velocity]
        target_velocities = [self.get_target_velocity(distance)]
        accelerations = [0.0]

        counter = 0
        
        # Simulate until we reach the end
        while distance < self.total_distance:
            # Get target velocity at current distance
            target_vel = self.get_target_velocity(distance)
            
            # Compute acceleration`` command
            accel = controller.compute(target_vel, velocity, self.dt)
            
            # Update velocity
            velocity += accel * self.dt
            velocity = min(max(0.0, velocity), 35)  # No negative velocities

            print(f"Time: {time:.1f} s, Acceleration {accel:.2f} m/s^2, Distance: {distance:.1f} m, Velocity: {velocity:.2f} m/s,Target Vel: {target_vel:.2f} m/s, ")
            
            # Update distance
            distance += velocity * self.dt
            
            # Update time
            time += self.dt
            
            # Store results
            times.append(time)
            distances.append(distance)
            velocities.append(velocity)
            target_velocities.append(target_vel)
            accelerations.append(accel)

            counter += 1
            
        return {
            'time': np.array(times),
            'distance': np.array(distances),
            'velocity': np.array(velocities),
            'target_velocity': np.array(target_velocities),
            'acceleration': np.array(accelerations)
        }


def plot_results(results):
    """Plot simulation results."""
    fig, axes = plt.subplots(3, 1, figsize=(10, 10))
    
    # Velocity tracking
    axes[0].plot(results['distance'], results['target_velocity'], 'r--', 
                 label='Target Velocity', linewidth=2)
    axes[0].plot(results['distance'], results['velocity'], 'b-', 
                 label='Actual Velocity', alpha=0.8)
    axes[0].set_xlabel('Distance (m)')
    axes[0].set_ylabel('Velocity (m/s)')
    axes[0].set_title('Velocity Profile Tracking')
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    
    # Velocity error
    error = results['target_velocity'] - results['velocity']
    axes[1].plot(results['distance'], error, 'g-')
    axes[1].set_xlabel('Distance (m)')
    axes[1].set_ylabel('Velocity Error (m/s)')
    axes[1].set_title('Tracking Error')
    axes[1].grid(True, alpha=0.3)
    axes[1].axhline(y=0, color='k', linestyle='--', alpha=0.5)
    
    # Acceleration
    axes[2].plot(results['distance'][:-1], results['acceleration'][:-1], 'orange')
    axes[2].set_xlabel('Distance (m)')
    axes[2].set_ylabel('Acceleration (m/s²)')
    axes[2].set_title('Commanded Acceleration')
    axes[2].grid(True, alpha=0.3)
    axes[2].axhline(y=0, color='k', linestyle='--', alpha=0.5)
    
    plt.tight_layout()
    return fig


def main():
    print(f"Simulation for custom prof ====")
    # DISTANCE = 10 * 1000
    # RESOL = 5 * 1000
    # distance_array = np.arange(0, DISTANCE, DISTANCE / RESOL)
    # # velocity_array = np.ones_like(distance_array) * 22 + 5 * np.sin(2 * np.pi * distance_array / DISTANCE * 3)
    # velocity_array = np.arange(1, 51, 50 / RESOL) + 5 * np.sin(2 * np.pi * distance_array / DISTANCE * 3)
    import pandas as pd
    import pandas as pd
    df = pd.read_csv('./run_dat.csv')
    distance_array = df['CumulativeDistance'].values
    velocity_array = df['Velocity'].values  # velocity is already in m/s
    
    # Filter out stops (velocity approx 0) to avoid infinite loop in distance-based simulation
    mask = velocity_array > 0.1
    distance_array = distance_array[mask]
    velocity_array = velocity_array[mask]
    
    # Create tracker and controller
    tracker = VelocityProfileTracker(distance_array, velocity_array, dt=60)
    controller = VelocityPIDController(kp=1.0, ki=0.2, kd=0.3, 
                                       max_accel=0.07, min_accel=-0.07)
    
    # Run simulation
    results = tracker.simulate(controller, initial_velocity=0.0)
    
    # Print statistics
    print(f"Total time: {results['time'][-1]:.2f} s")
    print(f"Total distance: {results['distance'][-1]:.2f} m")
    print(f"Final velocity: {results['velocity'][-1]:.2f} m/s")
    print(f"Mean absolute error: {np.mean(np.abs(results['target_velocity'] - results['velocity'])):.4f} m/s")
    print(f"Max absolute error: {np.max(np.abs(results['target_velocity'] - results['velocity'])):.4f} m/s")
    
    # Plot results
    fig = plot_results(results)
    plt.savefig('./vprof.png', dpi=150, bbox_inches='tight')
    print("\nPlot saved as 'vprof.png'")

    for ax in fig.axes:
        ax.set_xlim(0, distance_array[-1])
    plt.savefig('./vprof_zoomed.png', dpi=150, bbox_inches='tight')
    print("Zoomed plot saved as 'vprof_zoomed.png'")


if __name__ == "__main__":
    main()