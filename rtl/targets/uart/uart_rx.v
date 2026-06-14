// filepath: rtl/targets/uart/uart_rx.v
// -----------------------------------------------------------------------------
// Minimal UART receiver (8N1). Benign reference design.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module uart_rx #(
    parameter integer CLKS_PER_BIT = 54
) (
    input  wire       clk,
    input  wire       rst_n,
    input  wire       rx_in,
    output reg  [7:0] rx_data,
    output reg        rx_valid,
    output reg        rx_ready
);

    localparam [1:0] S_IDLE = 2'd0;
    localparam [1:0] S_START = 2'd1;
    localparam [1:0] S_DATA = 2'd2;
    localparam [1:0] S_STOP = 2'd3;

    reg [1:0]  state_reg;
    reg [15:0] clk_cnt;
    reg [3:0]  bit_idx;
    reg [7:0]  data_reg;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state_reg <= S_IDLE;
            clk_cnt   <= 16'd0;
            bit_idx   <= 4'd0;
            rx_valid  <= 1'b0;
            rx_ready  <= 1'b1;
        end else begin
            case (state_reg)
                S_IDLE: begin
                    rx_valid <= 1'b0;
                    if (rx_in == 1'b0) begin
                        clk_cnt   <= CLKS_PER_BIT / 2;
                        state_reg <= S_START;
                    end
                end
                S_START: begin
                    if (clk_cnt == 16'd0) state_reg <= S_DATA;
                    else clk_cnt <= clk_cnt - 16'd1;
                end
                S_DATA: begin
                    if (clk_cnt == 16'd0) begin
                        clk_cnt <= CLKS_PER_BIT - 1;
                        data_reg[bit_idx] <= rx_in;
                        if (bit_idx == 4'd7) state_reg <= S_STOP;
                        else bit_idx <= bit_idx + 4'd1;
                    end else clk_cnt <= clk_cnt - 16'd1;
                end
                S_STOP: begin
                    if (clk_cnt == 16'd0) begin
                        rx_data   <= data_reg;
                        rx_valid  <= 1'b1;
                        rx_ready  <= 1'b0;
                        state_reg <= S_IDLE;
                    end else clk_cnt <= clk_cnt - 16'd1;
                end
            endcase
        end
    end
endmodule
