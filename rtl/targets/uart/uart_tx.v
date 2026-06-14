// filepath: rtl/targets/uart/uart_tx.v
// -----------------------------------------------------------------------------
// Minimal UART transmitter (8N1). Benign reference design.
// -----------------------------------------------------------------------------

`timescale 1ns/1ps

module uart_tx #(
    parameter integer CLKS_PER_BIT = 54
) (
    input  wire       clk,
    input  wire       rst_n,
    input  wire [7:0] tx_data,
    input  wire       tx_valid,
    output reg        tx_ready,
    output reg        tx_out,
    output reg        tx_busy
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
            tx_out    <= 1'b1;
            tx_busy   <= 1'b0;
            tx_ready  <= 1'b1;
        end else begin
            case (state_reg)
                S_IDLE: begin
                    tx_out   <= 1'b1;
                    tx_busy  <= 1'b0;
                    tx_ready <= 1'b1;
                    if (tx_valid) begin
                        data_reg  <= tx_data;
                        tx_ready  <= 1'b0;
                        tx_busy   <= 1'b1;
                        tx_out    <= 1'b0;
                        state_reg <= S_START;
                    end
                end
                S_START: begin
                    if (clk_cnt == CLKS_PER_BIT - 1) begin
                        clk_cnt   <= 16'd0;
                        bit_idx   <= 4'd0;
                        state_reg <= S_DATA;
                    end else begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end
                end
                S_DATA: begin
                    tx_out <= data_reg[bit_idx];
                    if (clk_cnt == CLKS_PER_BIT - 1) begin
                        clk_cnt <= 16'd0;
                        if (bit_idx == 4'd7) state_reg <= S_STOP;
                        else bit_idx <= bit_idx + 4'd1;
                    end else begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end
                end
                S_STOP: begin
                    tx_out <= 1'b1;
                    if (clk_cnt == CLKS_PER_BIT - 1) begin
                        clk_cnt   <= 16'd0;
                        state_reg <= S_IDLE;
                    end else begin
                        clk_cnt <= clk_cnt + 16'd1;
                    end
                end
            endcase
        end
    end
endmodule
