#version 130

uniform float osg_FrameTime;

uniform vec4 gateway_colour;

uniform float field_opacity;

uniform float animation_speed;

uniform float scan_line_density;

uniform float scan_line_intensity;

uniform float energy_band_intensity;

uniform float energy_band_width;

uniform float edge_intensity;

uniform float pulse_intensity;

uniform float chevron_intensity;

uniform float animation_phase;

in vec2 field_uv;

out vec4 frag_colour;


float calculate_scan_lines(
    vec2 uv,
    float time
)
{

    float position = (
        uv.y * scan_line_density
        - time * 2.0
    );

    float distance_from_line = abs(
        fract(position) - 0.5
    );

    float antialias_width = max(
        fwidth(position),
        0.001
    );

    float line = 1.0 - smoothstep(
        0.025,
        0.025 + antialias_width,
        distance_from_line
    );

    // Fade fine scan lines when they become too small
    // to resolve reliably on the screen.

    float visibility = 1.0 - smoothstep(
        0.25,
        0.75,
        antialias_width
    );

    return line
        * visibility
        * scan_line_intensity;

}


float calculate_energy_band(
    vec2 uv,
    float time
)
{

    float band_position = fract(
        time * 0.22
    );

    float distance_from_band = abs(
        uv.y - band_position
    );

    distance_from_band = min(
        distance_from_band,
        1.0 - distance_from_band
    );

    float normalised_distance = (
        distance_from_band
        / energy_band_width
    );

    float band = exp(
        -normalised_distance
        * normalised_distance
    );

    return band * energy_band_intensity;

}


float calculate_edge_energy(
    vec2 uv
)
{

    float horizontal_distance = min(
        uv.x,
        1.0 - uv.x
    );

    float vertical_distance = min(
        uv.y,
        1.0 - uv.y
    );

    float horizontal_energy = exp(
        -horizontal_distance * 30.0
    );

    float vertical_energy = exp(
        -vertical_distance * 35.0
    );

    float energy = max(
        horizontal_energy,
        vertical_energy
    );

    return energy * edge_intensity;

}


float calculate_pulse(
    float time
)
{

    float pulse = (
        sin(time * 2.0) * 0.5
        + 0.5
    );

    return pulse * pulse_intensity;

}


float calculate_chevron(
    vec2 uv,
    float centre_y
)
{

    float horizontal_distance = abs(
        uv.x - 0.5
    );

    float chevron_height = (
        centre_y
        - horizontal_distance * 0.65
    );

    float distance_from_chevron = abs(
        uv.y - chevron_height
    );

    float antialias_width = max(
        fwidth(distance_from_chevron),
        0.001
    );

    float line = 1.0 - smoothstep(
        0.004,
        0.004 + antialias_width,
        distance_from_chevron
    );

    float horizontal_mask = 1.0 - smoothstep(
        0.085,
        0.105,
        horizontal_distance
    );

    return line * horizontal_mask;

}


float calculate_chevrons(
    vec2 uv,
    float time
)
{

    float movement = (
        sin(time * 2.0) * 0.018
    );

    float upper_chevron = calculate_chevron(
        uv,
        0.56 + movement
    );

    float lower_chevron = calculate_chevron(
        uv,
        0.48 + movement
    );

    float pulse = (
        sin(time * 3.0) * 0.2
        + 0.8
    );

    float chevrons = max(
        upper_chevron,
        lower_chevron
    );

    return chevrons
        * pulse
        * chevron_intensity;

}


void main()
{

    vec2 uv = field_uv;

    float time = (
        osg_FrameTime * animation_speed
        + animation_phase
    );

    float scan_lines = calculate_scan_lines(
        uv,
        time
    );

    float energy_band = calculate_energy_band(
        uv,
        time
    );

    float edge_energy = calculate_edge_energy(
        uv
    );

    float pulse = calculate_pulse(
        time
    );

    float chevrons = calculate_chevrons(
        uv,
        time
    );

    float base_energy = 0.25 + pulse;

    float total_energy = (
        base_energy
        + scan_lines
        + energy_band
        + edge_energy
        + chevrons
    );

    float brightness = clamp(
        total_energy,
        0.0,
        1.0
    );

    float alpha = clamp(
        field_opacity * total_energy,
        0.0,
        0.95
    );

    vec3 colour = gateway_colour.rgb * (
        0.55 + brightness * 0.45
    );

    frag_colour = vec4(
        colour,
        alpha * gateway_colour.a
    );

}